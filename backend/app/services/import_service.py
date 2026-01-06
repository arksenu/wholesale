import pandas as pd
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime
import os
import re

from app.models import Property, Owner, Transaction, Mortgage
from app.models.property import PropertyType
from app.models.owner import OwnerType
from app.schemas.common import ImportConfig, ImportResult
from app.services.geocoding_service import GeocodingService


class ImportService:
    def __init__(self, db: Session):
        self.db = db
        self.geocoder = GeocodingService()
    
    def preview_file(self, file_path: str, rows: int = 10) -> Dict[str, Any]:
        """Preview a file and return column info"""
        import numpy as np
        
        df = self._read_file(file_path, nrows=rows)
        
        # Replace NaN/Inf values with None for JSON serialization
        df = df.replace([np.inf, -np.inf], np.nan)
        
        # Convert to records and clean NaN values manually
        records = df.to_dict(orient="records")
        clean_records = []
        for record in records:
            clean_record = {}
            for key, value in record.items():
                if pd.isna(value):
                    clean_record[key] = None
                elif isinstance(value, float) and (np.isnan(value) or np.isinf(value)):
                    clean_record[key] = None
                else:
                    clean_record[key] = value
            clean_records.append(clean_record)
        
        # Get total rows efficiently (don't load entire file)
        try:
            if file_path.endswith('.csv'):
                # Count lines without loading entire file
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    total_rows = sum(1 for _ in f) - 1  # Subtract header
            else:
                total_rows = len(pd.read_excel(file_path))
        except Exception:
            total_rows = -1  # Unknown
        
        return {
            "columns": list(df.columns),
            "sample_data": clean_records,
            "total_rows": total_rows,
            "detected_mappings": self._detect_column_mappings(df.columns.tolist())
        }
    
    def _read_file(self, file_path: str, nrows: int = None) -> pd.DataFrame:
        """Read CSV or Excel file"""
        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            return pd.read_excel(file_path, nrows=nrows)
        else:
            return pd.read_csv(file_path, nrows=nrows, low_memory=False)
    
    def _detect_column_mappings(self, columns: List[str]) -> Dict[str, str]:
        """Auto-detect column mappings based on common naming patterns"""
        mappings = {}
        
        patterns = {
            "parcel_id": r"parcel|pin|apn|stateparcelnumber",
            "address": r"^address$|property.?addr|site.?addr|full.?addr|location.?addr",
            "street_number": r"stnumber|street.?num|house.?num|^number$",
            "street_direction": r"pre.?dir|street.?dir|direction",
            "street_name": r"street.?name|^street$",
            "street_suffix": r"suffix|street.?type",
            "city": r"city|municipality",
            "state": r"^state$",
            "zip_code": r"zip|postal",
            "owner_name": r"owner|name|grantor|grantee",
            "mailing_address": r"mail.*addr|mailing.*addr|owner.*addr",
            "mailing_city": r"mail.*city|mailing.*city|owner.*city",
            "mailing_state": r"mail.*state|mailing.*state|owner.*state",
            "mailing_zip": r"mail.*zip|mailing.*zip|owner.*zip",
            "assessed_value": r"assessed|total.*value|market.*value|appraised",
            "land_value": r"land.*value|land.*assess",
            "improvement_value": r"improve.*value|building.*value|structure.*value",
            "bedrooms": r"bed|br|bedroom",
            "bathrooms": r"bath|ba|bathroom",
            "sqft": r"sqft|sq.*ft|square.*feet|living.*area|heated.*area",
            "lot_size": r"lot.*size|lot.*sqft|lot.*acres|land.*area",
            "year_built": r"year.*built|yr.*built|built|age",
            "property_type": r"property.*type|land.*use|class|zoning",
            "sale_date": r"sale.*date|transfer.*date|recorded.*date",
            "sale_price": r"sale.*price|sale.*amount|price|consideration",
            "is_tax_delinquent": r"tax.*delin|delinquent|tax.*lien",
            "is_vacant": r"vacant|occupancy",
            "has_code_violations": r"code.*viol|violation",
        }
        
        for col in columns:
            col_lower = col.lower()
            for field, pattern in patterns.items():
                if re.search(pattern, col_lower):
                    if field not in mappings:  # Don't override if already found
                        mappings[field] = col
                    break
        
        return mappings
    
    def import_properties(
        self,
        file_path: str,
        config: ImportConfig
    ) -> ImportResult:
        """Import properties from CSV/Excel file"""
        df = self._read_file(file_path)
        
        # Skip rows if configured
        if config.skip_rows:
            df = df.iloc[config.skip_rows:]
        
        result = ImportResult(
            total_rows=len(df),
            imported=0,
            updated=0,
            skipped=0,
            errors=[]
        )
        
        # Create column mapping dict
        mapping = {m.source_column: m.target_field for m in config.mappings}
        
        for idx, row in df.iterrows():
            try:
                property_data = self._map_row_to_property(row, mapping, config)
                
                if not property_data.get("parcel_id"):
                    result.skipped += 1
                    continue
                
                # Check for existing property
                existing = (
                    self.db.query(Property)
                    .filter(Property.parcel_id == property_data["parcel_id"])
                    .first()
                )
                
                if existing:
                    # Update existing
                    self._update_property(existing, property_data)
                    result.updated += 1
                else:
                    # Create new
                    self._create_property(property_data)
                    result.imported += 1
                
                # Commit every 100 rows
                if (result.imported + result.updated) % 100 == 0:
                    self.db.commit()
                
            except Exception as e:
                result.errors.append({
                    "row": idx + 1,
                    "error": str(e),
                    "data": row.to_dict()
                })
                result.skipped += 1
        
        self.db.commit()
        return result
    
    def _map_row_to_property(
        self,
        row: pd.Series,
        mapping: Dict[str, str],
        config: ImportConfig
    ) -> Dict[str, Any]:
        """Map a row to property data using column mappings"""
        data = {
            "county": config.county,
            "state": config.state,
        }
        
        # Track address parts for combining
        address_parts = {
            "street_number": "",
            "street_direction": "",
            "street_name": "",
            "street_suffix": "",
        }
        
        for source_col, target_field in mapping.items():
            if source_col in row.index:
                value = row[source_col]
                
                # Skip NaN values
                if pd.isna(value):
                    continue
                
                # Apply transformations
                value = self._transform_value(target_field, value)
                
                # Collect address parts
                if target_field in address_parts:
                    address_parts[target_field] = str(value).strip() if value else ""
                elif target_field.startswith("owner_") or target_field.startswith("mailing_"):
                    # Owner fields - handle separately
                    data[target_field] = value
                else:
                    data[target_field] = value
        
        # Combine address parts if no full address was provided
        if not data.get("address") and any(address_parts.values()):
            parts = []
            if address_parts["street_number"]:
                parts.append(address_parts["street_number"])
            if address_parts["street_direction"]:
                parts.append(address_parts["street_direction"])
            if address_parts["street_name"]:
                parts.append(address_parts["street_name"])
            if address_parts["street_suffix"]:
                parts.append(address_parts["street_suffix"])
            data["address"] = " ".join(parts)
        
        return data
    
    def _transform_value(self, field: str, value: Any) -> Any:
        """Transform value based on field type"""
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return None
        
        # Convert to cents for monetary fields
        if field in ["assessed_value", "land_value", "improvement_value", 
                      "estimated_market_value", "sale_price"]:
            try:
                return int(float(str(value).replace(",", "").replace("$", "")) * 100)
            except (ValueError, TypeError):
                return None
        
        # Parse integers
        if field in ["bedrooms", "sqft", "lot_size_sqft", "year_built", "stories"]:
            try:
                return int(float(value))
            except (ValueError, TypeError):
                return None
        
        # Street number - convert to int string (removes .0)
        if field == "street_number":
            try:
                return str(int(float(value)))
            except (ValueError, TypeError):
                return str(value).replace(".0", "") if value else ""
        
        # Parse decimals
        if field in ["bathrooms", "lot_size_acres"]:
            try:
                return float(value)
            except (ValueError, TypeError):
                return None
        
        # Parse dates
        if field in ["sale_date", "recording_date"]:
            try:
                return pd.to_datetime(value).date()
            except:
                return None
        
        # Property type mapping
        if field == "property_type":
            return self._map_property_type(str(value))
        
        # Parse boolean fields
        if field in ["is_tax_delinquent", "is_vacant", "has_code_violations"]:
            if isinstance(value, bool):
                return value
            str_val = str(value).lower().strip()
            return str_val in ["true", "yes", "1", "y", "t", "x"]
        
        # Clean strings
        if isinstance(value, str):
            return value.strip()
        
        return value
    
    def _map_property_type(self, value: str) -> PropertyType:
        """Map property type strings to enum"""
        value_lower = value.lower()
        
        if any(x in value_lower for x in ["single", "sfr", "residential", "1 family"]):
            return PropertyType.SFR
        elif any(x in value_lower for x in ["multi", "duplex", "triplex", "2 family", "3 family", "4 family"]):
            return PropertyType.MULTI_FAMILY
        elif any(x in value_lower for x in ["condo", "condominium"]):
            return PropertyType.CONDO
        elif any(x in value_lower for x in ["townhouse", "townhome", "town house"]):
            return PropertyType.TOWNHOUSE
        elif any(x in value_lower for x in ["land", "vacant", "lot"]):
            return PropertyType.LAND
        elif any(x in value_lower for x in ["commercial", "retail", "office", "industrial"]):
            return PropertyType.COMMERCIAL
        elif any(x in value_lower for x in ["mobile", "manufactured"]):
            return PropertyType.MOBILE_HOME
        else:
            return PropertyType.OTHER
    
    def _create_property(self, data: Dict[str, Any]) -> Property:
        """Create a new property with owner"""
        # Extract owner data
        owner_data = {
            "name": data.pop("owner_name", None),
            "mailing_address": data.pop("mailing_address", None),
            "mailing_city": data.pop("mailing_city", None),
            "mailing_state": data.pop("mailing_state", None),
            "mailing_zip": data.pop("mailing_zip", None),
        }
        
        # Create or get owner
        owner = None
        if owner_data.get("name"):
            owner_data["property_zip"] = data.get("zip_code", "")
            owner = self._get_or_create_owner(owner_data, data.get("address"), data.get("state", "IN"))
        
        # Create property
        property = Property(**data)
        if owner:
            property.owner = owner
        
        self.db.add(property)
        
        # Calculate equity and free & clear status
        self._calculate_equity_fields(property)
        
        # Try to geocode
        if data.get("address") and data.get("city"):
            self._geocode_property(property)
        
        return property
    
    def _update_property(self, property: Property, data: Dict[str, Any]) -> Property:
        """Update existing property"""
        # Extract owner data
        owner_data = {
            "name": data.pop("owner_name", None),
            "mailing_address": data.pop("mailing_address", None),
            "mailing_city": data.pop("mailing_city", None),
            "mailing_state": data.pop("mailing_state", None),
            "mailing_zip": data.pop("mailing_zip", None),
        }
        
        # Update owner if name changed
        if owner_data.get("name"):
            if not property.owner or property.owner.name != owner_data["name"]:
                owner_data["property_zip"] = data.get("zip_code") or property.zip_code or ""
                property.owner = self._get_or_create_owner(
                    owner_data, data.get("address") or property.address, 
                    data.get("state") or property.state
                )
        
        # Update property fields
        for field, value in data.items():
            if hasattr(property, field) and value is not None:
                setattr(property, field, value)
        
        property.last_updated = datetime.utcnow()
        
        # Recalculate equity fields
        self._calculate_equity_fields(property)
        
        return property
    
    def _get_or_create_owner(
        self,
        owner_data: Dict[str, Any],
        property_address: str,
        property_state: str
    ) -> Owner:
        """Get existing owner or create new one"""
        name = owner_data.get("name")
        if not name:
            return None
        
        normalized_name = Owner.normalize_name(name)
        mailing_zip = owner_data.get("mailing_zip")
        
        # Try to find existing owner
        existing = (
            self.db.query(Owner)
            .filter(
                Owner.name_normalized == normalized_name,
                Owner.mailing_zip == mailing_zip
            )
            .first()
        )
        
        if existing:
            existing.property_count += 1
            return existing
        
        # Create new owner
        owner = Owner(
            name=name,
            name_normalized=normalized_name,
            owner_type=Owner.detect_owner_type(name),
            mailing_address=owner_data.get("mailing_address"),
            mailing_city=owner_data.get("mailing_city"),
            mailing_state=owner_data.get("mailing_state"),
            mailing_zip=mailing_zip,
        )
        
        # Calculate absentee status with smart address comparison
        property_zip = owner_data.get("property_zip", "")
        mailing_zip = owner_data.get("mailing_zip", "")
        
        property_key = self._normalize_address_for_comparison(property_address, property_zip)
        mailing_key = self._normalize_address_for_comparison(
            owner_data.get("mailing_address"), 
            mailing_zip
        )
        
        # Only mark as absentee if both addresses exist and are meaningfully different
        owner.is_absentee = bool(
            property_key and 
            mailing_key and 
            property_key != mailing_key
        )
        
        owner.is_out_of_state = bool(
            owner_data.get("mailing_state") and 
            owner_data.get("mailing_state").upper() != property_state.upper()
        )
        
        self.db.add(owner)
        return owner
    
    def _calculate_equity_fields(self, property: Property):
        """Calculate equity and free & clear status for a property"""
        # Use assessed value as estimated market value if not set
        if not property.estimated_market_value and property.assessed_value:
            property.estimated_market_value = property.assessed_value
        
        if property.estimated_market_value:
            # Calculate mortgage balance from related mortgages (if any loaded)
            total_mortgage = 0
            if hasattr(property, 'mortgages') and property.mortgages:
                total_mortgage = sum(
                    m.estimated_remaining_balance or 0
                    for m in property.mortgages
                    if not m.is_released
                )
            
            property.estimated_equity = property.estimated_market_value - total_mortgage
            if property.estimated_market_value > 0:
                property.equity_percentage = (
                    property.estimated_equity / property.estimated_market_value * 100
                )
            
            # Property is free and clear if no mortgage balance
            property.is_free_and_clear = total_mortgage == 0

    def _normalize_address_for_comparison(self, address: str, zip_code: str = "") -> str:
        """
        Normalize an address for comparison to detect absentee owners.
        Extracts: street number + normalized street name + zip (first 5 digits)
        Ignores: unit numbers, apartment numbers, direction suffixes
        """
        if not address:
            return ""
        
        import re
        
        addr = str(address).upper().strip()
        
        # Remove common unit/apartment identifiers
        unit_patterns = [
            r'\s*#\s*\d+.*$',           # #306, #A, etc.
            r'\s*APT\.?\s*\w+.*$',      # APT 5, APT. A
            r'\s*UNIT\.?\s*\w+.*$',     # UNIT 5, UNIT A
            r'\s*STE\.?\s*\w+.*$',      # STE 100, SUITE 100
            r'\s*SUITE\.?\s*\w+.*$',
            r'\s*FL\.?\s*\d+.*$',       # FL 2, FLOOR 2
            r'\s*FLOOR\.?\s*\d+.*$',
            r'\s*BLDG\.?\s*\w+.*$',     # BLDG A
            r'\s*BUILDING\.?\s*\w+.*$',
        ]
        for pattern in unit_patterns:
            addr = re.sub(pattern, '', addr, flags=re.IGNORECASE)
        
        # Standardize street suffixes
        suffix_map = {
            r'\bAVENUE\b': 'AVE',
            r'\bAV\b': 'AVE',
            r'\bSTREET\b': 'ST',
            r'\bDRIVE\b': 'DR',
            r'\bDRV\b': 'DR',
            r'\bBOULEVARD\b': 'BLVD',
            r'\bROAD\b': 'RD',
            r'\bLANE\b': 'LN',
            r'\bCOURT\b': 'CT',
            r'\bCIRCLE\b': 'CIR',
            r'\bPLACE\b': 'PL',
            r'\bTERRACE\b': 'TER',
            r'\bPARKWAY\b': 'PKWY',
            r'\bHIGHWAY\b': 'HWY',
        }
        for pattern, replacement in suffix_map.items():
            addr = re.sub(pattern, replacement, addr)
        
        # Extract street number (first number in address)
        street_num_match = re.match(r'^(\d+)', addr)
        street_num = street_num_match.group(1) if street_num_match else ""
        
        # Remove the street number and any .0 artifacts
        addr_without_num = re.sub(r'^\d+\.?\d*\s*', '', addr)
        
        # Remove directional prefixes/suffixes for comparison (N, S, E, W, NE, NW, SE, SW)
        addr_without_num = re.sub(r'\b[NSEW]{1,2}\b\.?\s*', ' ', addr_without_num)
        
        # Extract just the street name (first word after removing number and direction)
        words = addr_without_num.split()
        street_name = words[0] if words else ""
        
        # Normalize zip to first 5 digits
        zip_normalized = re.sub(r'[^0-9]', '', str(zip_code or ""))[:5]
        
        # Create comparison key: number + street name + zip
        key = f"{street_num}|{street_name}|{zip_normalized}".strip("|")
        
        return key

    def _geocode_property(self, property: Property):
        """Geocode a property address"""
        full_address = f"{property.address}, {property.city}, {property.state} {property.zip_code}"
        
        coords = self.geocoder.geocode(full_address)
        if coords:
            property.latitude = coords["latitude"]
            property.longitude = coords["longitude"]
            # Set PostGIS point
            from sqlalchemy import func
            property.location = func.ST_SetSRID(
                func.ST_MakePoint(coords["longitude"], coords["latitude"]), 
                4326
            )
    
    def import_transactions(
        self,
        file_path: str,
        config: ImportConfig
    ) -> ImportResult:
        """Import transaction records"""
        df = self._read_file(file_path)
        
        if config.skip_rows:
            df = df.iloc[config.skip_rows:]
        
        result = ImportResult(
            total_rows=len(df),
            imported=0,
            updated=0,
            skipped=0,
            errors=[]
        )
        
        mapping = {m.source_column: m.target_field for m in config.mappings}
        
        for idx, row in df.iterrows():
            try:
                data = {}
                for source_col, target_field in mapping.items():
                    if source_col in row.index:
                        value = row[source_col]
                        if not pd.isna(value):
                            data[target_field] = self._transform_value(target_field, value)
                
                parcel_id = data.get("parcel_id")
                if not parcel_id:
                    result.skipped += 1
                    continue
                
                # Find property
                property = (
                    self.db.query(Property)
                    .filter(Property.parcel_id == parcel_id)
                    .first()
                )
                
                if not property:
                    result.skipped += 1
                    continue
                
                # Create transaction
                data["property_id"] = property.id
                transaction = Transaction(**data)
                self.db.add(transaction)
                result.imported += 1
                
                if result.imported % 100 == 0:
                    self.db.commit()
                
            except Exception as e:
                result.errors.append({
                    "row": idx + 1,
                    "error": str(e)
                })
                result.skipped += 1
        
        self.db.commit()
        return result

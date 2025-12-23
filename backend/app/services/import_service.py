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
        df = self._read_file(file_path, nrows=rows)
        
        return {
            "columns": list(df.columns),
            "sample_data": df.to_dict(orient="records"),
            "total_rows": len(pd.read_csv(file_path)) if file_path.endswith('.csv') else len(pd.read_excel(file_path)),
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
            "parcel_id": r"parcel|pin|apn|id",
            "address": r"address|street|property.?addr|site.?addr|location",
            "city": r"city|municipality",
            "state": r"state",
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
        
        for source_col, target_field in mapping.items():
            if source_col in row.index:
                value = row[source_col]
                
                # Skip NaN values
                if pd.isna(value):
                    continue
                
                # Apply transformations
                value = self._transform_value(target_field, value)
                
                if target_field.startswith("owner_") or target_field.startswith("mailing_"):
                    # Owner fields - handle separately
                    data[target_field] = value
                else:
                    data[target_field] = value
        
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
            owner = self._get_or_create_owner(owner_data, data.get("address"), data.get("state", "IN"))
        
        # Create property
        property = Property(**data)
        if owner:
            property.owner = owner
        
        self.db.add(property)
        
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
                property.owner = self._get_or_create_owner(
                    owner_data, data.get("address") or property.address, 
                    data.get("state") or property.state
                )
        
        # Update property fields
        for field, value in data.items():
            if hasattr(property, field) and value is not None:
                setattr(property, field, value)
        
        property.last_updated = datetime.utcnow()
        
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
        
        # Calculate absentee status
        property_addr_normalized = (property_address or "").lower().strip()
        mailing_addr_normalized = (owner_data.get("mailing_address") or "").lower().strip()
        
        owner.is_absentee = bool(
            mailing_addr_normalized and 
            property_addr_normalized and 
            mailing_addr_normalized != property_addr_normalized
        )
        
        owner.is_out_of_state = bool(
            owner_data.get("mailing_state") and 
            owner_data.get("mailing_state").upper() != property_state.upper()
        )
        
        self.db.add(owner)
        return owner
    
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

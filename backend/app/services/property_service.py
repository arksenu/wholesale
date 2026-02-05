from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, text
from typing import List, Optional, Tuple
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

from app.models import Property, Owner, Transaction, Mortgage
from app.models.owner import OwnerType
from app.schemas.property import PropertyCreate, PropertyUpdate, PropertyFilters


class PropertyService:
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, property_id: int) -> Optional[Property]:
        """Get property by ID with related data"""
        return (
            self.db.query(Property)
            .options(
                joinedload(Property.owner),
                joinedload(Property.transactions),
                joinedload(Property.mortgages),
            )
            .filter(Property.id == property_id, Property.is_deleted == False)
            .first()
        )
    
    def get_by_parcel_id(self, parcel_id: str) -> Optional[Property]:
        """Get property by parcel ID"""
        return (
            self.db.query(Property)
            .filter(Property.parcel_id == parcel_id, Property.is_deleted == False)
            .first()
        )
    
    def list(
        self,
        filters: PropertyFilters,
        page: int = 1,
        page_size: int = 50
    ) -> Tuple[List[Property], int]:
        """List properties with filters"""
        query = (
            self.db.query(Property)
            .options(joinedload(Property.owner))
            .filter(Property.is_deleted == False)
        )
        
        # Apply filters
        query = self._apply_filters(query, filters)
        
        # Get total count
        total = query.count()
        
        # Apply sorting
        query = self._apply_sorting(query, filters.sort_by, filters.sort_order)
        
        # Apply pagination
        offset = (page - 1) * page_size
        properties = query.offset(offset).limit(page_size).all()
        
        return properties, total
    
    def _apply_filters(self, query, filters: PropertyFilters):
        """Apply all filters to query"""
        
        # Quick filters - Absentee
        if filters.is_absentee is True:
            query = query.join(Owner).filter(Owner.is_absentee == True)
        elif filters.is_absentee is False:
            query = query.join(Owner).filter(Owner.is_absentee == False)
        
        # Out of state absentee
        if filters.is_out_of_state_absentee is True:
            query = query.join(Owner).filter(
                Owner.is_absentee == True,
                Owner.is_out_of_state == True
            )
        
        # Owner occupied (not absentee)
        if filters.is_owner_occupied is True:
            query = query.join(Owner).filter(Owner.is_absentee == False)
        
        # Vacant
        if filters.is_vacant is not None:
            query = query.filter(Property.is_vacant == filters.is_vacant)
        
        # High equity (>40%)
        if filters.is_high_equity is True:
            query = query.filter(Property.equity_percentage >= 40)
        
        # Free and clear
        if filters.is_free_and_clear is not None:
            query = query.filter(Property.is_free_and_clear == filters.is_free_and_clear)
        
        # Unknown equity
        if filters.has_unknown_equity is True:
            query = query.filter(Property.estimated_equity == None)
        
        # Tax delinquent
        if filters.is_tax_delinquent is not None:
            query = query.filter(Property.is_tax_delinquent == filters.is_tax_delinquent)
        
        # Code violations
        if filters.has_code_violations is not None:
            query = query.filter(Property.has_code_violations == filters.has_code_violations)
        
        # Owner type filters
        if filters.is_corporate_owned is True:
            query = query.join(Owner).filter(Owner.owner_type == OwnerType.CORPORATE)
        if filters.is_trust_owned is True:
            query = query.join(Owner).filter(Owner.owner_type == OwnerType.TRUST)
        if filters.is_individual_owner is True:
            query = query.join(Owner).filter(Owner.owner_type == OwnerType.INDIVIDUAL)
        
        # Tired landlord (absentee + multiple properties + long ownership)
        if filters.is_tired_landlord is True:
            query = query.join(Owner).filter(
                Owner.is_absentee == True,
                Owner.property_count >= 2,
                Property.years_owned >= 5
            )
        
        # Value range filters
        if filters.min_estimated_value is not None:
            query = query.filter(Property.estimated_market_value >= filters.min_estimated_value)
        if filters.max_estimated_value is not None:
            query = query.filter(Property.estimated_market_value <= filters.max_estimated_value)
        
        if filters.min_assessed_value is not None:
            query = query.filter(Property.assessed_value >= filters.min_assessed_value)
        if filters.max_assessed_value is not None:
            query = query.filter(Property.assessed_value <= filters.max_assessed_value)
        
        # Equity filters
        if filters.min_equity is not None:
            query = query.filter(Property.estimated_equity >= filters.min_equity)
        if filters.max_equity is not None:
            query = query.filter(Property.estimated_equity <= filters.max_equity)
        
        if filters.min_equity_percent is not None:
            query = query.filter(Property.equity_percentage >= filters.min_equity_percent)
        if filters.max_equity_percent is not None:
            query = query.filter(Property.equity_percentage <= filters.max_equity_percent)
        
        # Property characteristics
        if filters.min_bedrooms is not None:
            query = query.filter(Property.bedrooms >= filters.min_bedrooms)
        if filters.max_bedrooms is not None:
            query = query.filter(Property.bedrooms <= filters.max_bedrooms)
        
        if filters.min_bathrooms is not None:
            query = query.filter(Property.bathrooms >= filters.min_bathrooms)
        if filters.max_bathrooms is not None:
            query = query.filter(Property.bathrooms <= filters.max_bathrooms)
        
        if filters.min_sqft is not None:
            query = query.filter(Property.sqft >= filters.min_sqft)
        if filters.max_sqft is not None:
            query = query.filter(Property.sqft <= filters.max_sqft)
        
        if filters.min_lot_size is not None:
            query = query.filter(Property.lot_size_sqft >= filters.min_lot_size)
        if filters.max_lot_size is not None:
            query = query.filter(Property.lot_size_sqft <= filters.max_lot_size)
        
        if filters.min_year_built is not None:
            query = query.filter(Property.year_built >= filters.min_year_built)
        if filters.max_year_built is not None:
            query = query.filter(Property.year_built <= filters.max_year_built)
        
        # Years owned
        if filters.min_years_owned is not None:
            query = query.filter(Property.years_owned >= filters.min_years_owned)
        if filters.max_years_owned is not None:
            query = query.filter(Property.years_owned <= filters.max_years_owned)
        
        # Property types
        if filters.property_types:
            query = query.filter(Property.property_type.in_(filters.property_types))
        
        # Location filters
        if filters.zip_codes:
            query = query.filter(Property.zip_code.in_(filters.zip_codes))
        if filters.cities:
            query = query.filter(Property.city.in_(filters.cities))
        if filters.neighborhoods:
            query = query.filter(Property.neighborhood.in_(filters.neighborhoods))
        if filters.subdivisions:
            query = query.filter(Property.subdivision.in_(filters.subdivisions))
        
        # Radius filter
        if filters.center_lat and filters.center_lng and filters.radius_miles:
            # Use PostGIS for distance calculation
            # Convert miles to meters (1 mile = 1609.34 meters)
            radius_meters = filters.radius_miles * 1609.34
            point = func.ST_SetSRID(
                func.ST_MakePoint(filters.center_lng, filters.center_lat), 
                4326
            )
            query = query.filter(
                func.ST_DWithin(
                    func.ST_Transform(Property.location, 3857),
                    func.ST_Transform(point, 3857),
                    radius_meters
                )
            )
        
        # Text search
        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.outerjoin(Owner).filter(
                or_(
                    Property.address.ilike(search_term),
                    Property.parcel_id.ilike(search_term),
                    Owner.name.ilike(search_term)
                )
            )
        
        return query
    
    def _apply_sorting(self, query, sort_by: str = None, sort_order: str = "desc"):
        """Apply sorting to query"""
        sort_columns = {
            "created_at": Property.created_at,
            "address": Property.address,
            "estimated_value": Property.estimated_market_value,
            "assessed_value": Property.assessed_value,
            "equity": Property.estimated_equity,
            "equity_percent": Property.equity_percentage,
            "year_built": Property.year_built,
            "sqft": Property.sqft,
            "bedrooms": Property.bedrooms,
            "years_owned": Property.years_owned,
        }
        
        column = sort_columns.get(sort_by, Property.created_at)
        
        if sort_order == "asc":
            return query.order_by(column.asc())
        return query.order_by(column.desc())
    
    def create(self, data: PropertyCreate) -> Property:
        """Create a new property"""
        # Handle owner
        owner = None
        if data.owner_name:
            owner = self._get_or_create_owner(data)
        
        property_dict = data.model_dump(exclude={
            "owner_name", "owner_mailing_address", "owner_mailing_city",
            "owner_mailing_state", "owner_mailing_zip"
        })
        
        property = Property(**property_dict)
        if owner:
            property.owner = owner
        
        self.db.add(property)
        self.db.commit()
        self.db.refresh(property)
        
        # Calculate derived fields
        self.update_calculated_fields(property)
        
        return property
    
    def update(self, property_id: int, data: PropertyUpdate) -> Optional[Property]:
        """Update a property"""
        property = self.get(property_id)
        if not property:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(property, field, value)
        
        property.last_updated = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(property)
        
        # Recalculate derived fields
        self.update_calculated_fields(property)
        
        return property
    
    def delete(self, property_id: int) -> bool:
        """Soft delete a property"""
        property = self.get(property_id)
        if not property:
            return False
        
        property.is_deleted = True
        self.db.commit()
        return True
    
    def _get_or_create_owner(self, data: PropertyCreate) -> Owner:
        """Get existing owner or create new one"""
        normalized_name = Owner.normalize_name(data.owner_name)
        
        # Try to find existing owner by normalized name and mailing address
        existing = (
            self.db.query(Owner)
            .filter(
                Owner.name_normalized == normalized_name,
                Owner.mailing_zip == data.owner_mailing_zip
            )
            .first()
        )
        
        if existing:
            # Update property count
            existing.property_count += 1
            return existing
        
        # Create new owner
        owner = Owner(
            name=data.owner_name,
            name_normalized=normalized_name,
            owner_type=Owner.detect_owner_type(data.owner_name),
            mailing_address=data.owner_mailing_address,
            mailing_city=data.owner_mailing_city,
            mailing_state=data.owner_mailing_state,
            mailing_zip=data.owner_mailing_zip,
        )
        
        # Calculate absentee status
        property_address_normalized = data.address.lower().strip() if data.address else ""
        mailing_normalized = (data.owner_mailing_address or "").lower().strip()
        
        owner.is_absentee = (
            mailing_normalized and 
            property_address_normalized and 
            mailing_normalized != property_address_normalized
        )
        
        owner.is_out_of_state = (
            data.owner_mailing_state and 
            data.owner_mailing_state.upper() != data.state.upper()
        )
        
        self.db.add(owner)
        return owner
    
    def update_calculated_fields(self, property: Property):
        """Update calculated fields for a property"""
        # Calculate equity
        if property.estimated_market_value:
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
            
            property.is_free_and_clear = total_mortgage == 0
        
        # Calculate years owned
        if property.transactions:
            last_sale = max(
                (t for t in property.transactions if t.sale_date),
                key=lambda t: t.sale_date,
                default=None
            )
            if last_sale and last_sale.sale_date:
                years = relativedelta(date.today(), last_sale.sale_date).years
                months = relativedelta(date.today(), last_sale.sale_date).months
                property.years_owned = years + (months / 12)
        
        self.db.commit()
    
    def get_filter_options(self) -> dict:
        """Get available filter options (for dropdowns)"""
        zip_codes = (
            self.db.query(Property.zip_code)
            .filter(Property.zip_code != None, Property.is_deleted == False)
            .distinct()
            .all()
        )
        
        cities = (
            self.db.query(Property.city)
            .filter(Property.city != None, Property.is_deleted == False)
            .distinct()
            .all()
        )
        
        neighborhoods = (
            self.db.query(Property.neighborhood)
            .filter(Property.neighborhood != None, Property.is_deleted == False)
            .distinct()
            .all()
        )
        
        return {
            "zip_codes": sorted([z[0] for z in zip_codes if z[0]]),
            "cities": sorted([c[0] for c in cities if c[0]]),
            "neighborhoods": sorted([n[0] for n in neighborhoods if n[0]]),
        }
    
    def recalculate_all_fields(self) -> int:
        """Recalculate equity and status fields for all properties"""
        properties = (
            self.db.query(Property)
            .options(joinedload(Property.mortgages))
            .filter(Property.is_deleted == False)
            .all()
        )
        
        count = 0
        for property in properties:
            # Use assessed value as market value if not set
            if not property.estimated_market_value and property.assessed_value:
                property.estimated_market_value = property.assessed_value
            
            if property.estimated_market_value:
                # Calculate mortgage balance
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
            
            # Auto-set is_listed if MLS status indicates active listing
            if property.mls_status:
                status_lower = str(property.mls_status).lower()
                property.is_listed = status_lower in ['active', 'pending', 'coming soon', 'yes', 'true', '1']
            
            # Auto-set is_in_foreclosure if foreclosure status exists
            if property.foreclosure_status:
                status_lower = str(property.foreclosure_status).lower()
                if status_lower and status_lower not in ['no', 'none', 'false', '0', '']:
                    property.is_in_foreclosure = True
            
            count += 1
            
            # Commit in batches
            if count % 500 == 0:
                self.db.commit()
        
        self.db.commit()
        return count
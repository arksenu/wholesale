from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime, 
    ForeignKey, Numeric, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geometry
from datetime import datetime
import enum

from app.core.database import Base


class PropertyType(str, enum.Enum):
    SFR = "sfr"  # Single Family Residential
    MULTI_FAMILY = "multi_family"
    CONDO = "condo"
    TOWNHOUSE = "townhouse"
    LAND = "land"
    COMMERCIAL = "commercial"
    MOBILE_HOME = "mobile_home"
    OTHER = "other"


class Property(Base):
    __tablename__ = "properties"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # County identifiers
    parcel_id = Column(String(50), unique=True, index=True, nullable=False)
    county = Column(String(100), default="Marion", index=True)
    state = Column(String(2), default="IN", index=True)
    
    # Address
    address = Column(String(255), nullable=False, index=True)
    city = Column(String(100), index=True)
    zip_code = Column(String(10), index=True)
    
    # Property characteristics
    property_type = Column(SQLEnum(PropertyType), default=PropertyType.SFR, index=True)
    bedrooms = Column(Integer)
    bathrooms = Column(Numeric(3, 1))
    sqft = Column(Integer)
    lot_size_sqft = Column(Integer)
    lot_size_acres = Column(Numeric(10, 4))
    year_built = Column(Integer, index=True)
    stories = Column(Integer)
    
    # Assessed values (stored in cents)
    assessed_value = Column(BigInteger)  # Total assessed value in cents
    land_value = Column(BigInteger)  # Land value in cents
    improvement_value = Column(BigInteger)  # Improvement value in cents
    
    # Estimated market value (calculated or from external source)
    estimated_market_value = Column(BigInteger)  # In cents
    
    # Geographic data
    latitude = Column(Numeric(10, 7))
    longitude = Column(Numeric(10, 7))
    location = Column(Geometry('POINT', srid=4326))
    
    # Neighborhood/subdivision
    subdivision = Column(String(255))
    neighborhood = Column(String(255))
    
    # Status flags
    is_vacant = Column(Boolean, default=False)
    has_code_violations = Column(Boolean, default=False)
    is_tax_delinquent = Column(Boolean, default=False, index=True)
    
    # Additional data
    legal_description = Column(Text)
    zoning = Column(String(50))
    additional_data = Column(JSONB, default=dict)
    
    # Metadata
    data_source = Column(String(100))
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False, index=True)
    
    # Relationships
    owner_id = Column(BigInteger, ForeignKey("owners.id"), index=True)
    owner = relationship("Owner", back_populates="properties")
    transactions = relationship("Transaction", back_populates="property", order_by="desc(Transaction.sale_date)")
    mortgages = relationship("Mortgage", back_populates="property", order_by="desc(Mortgage.recording_date)")
    leads = relationship("Lead", back_populates="linked_property")
    deals = relationship("Deal", back_populates="linked_property")
    
    # Calculated fields (stored for performance)
    estimated_equity = Column(BigInteger)  # In cents
    equity_percentage = Column(Numeric(5, 2))
    years_owned = Column(Numeric(5, 2))
    is_free_and_clear = Column(Boolean, default=False, index=True)
    
    __table_args__ = (
        Index('idx_property_location', 'latitude', 'longitude'),
        Index('idx_property_value_range', 'estimated_market_value'),
        Index('idx_property_equity', 'estimated_equity', 'equity_percentage'),
        Index('idx_property_search', 'city', 'zip_code', 'property_type'),
    )
    
    def __repr__(self):
        return f"<Property {self.parcel_id}: {self.address}>"
    
    @property
    def full_address(self):
        parts = [self.address]
        if self.city:
            parts.append(self.city)
        if self.state:
            parts.append(self.state)
        if self.zip_code:
            parts.append(self.zip_code)
        return ", ".join(parts)
    
    def calculate_equity(self):
        """Calculate estimated equity based on market value and mortgages"""
        if not self.estimated_market_value:
            return None, None
        
        total_mortgage_balance = sum(
            m.estimated_remaining_balance or 0 
            for m in self.mortgages 
            if m.estimated_remaining_balance
        )
        
        equity = self.estimated_market_value - total_mortgage_balance
        equity_pct = (equity / self.estimated_market_value * 100) if self.estimated_market_value > 0 else 0
        
        return equity, equity_pct

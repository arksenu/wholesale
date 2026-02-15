from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime, Date,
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
    property_type_detail = Column(String(100))  # More specific type from data source
    bedrooms = Column(Integer)
    bathrooms = Column(Numeric(3, 1))
    sqft = Column(Integer)
    lot_size_sqft = Column(Integer)
    lot_size_acres = Column(Numeric(10, 4))
    year_built = Column(Integer, index=True)
    stories = Column(Integer)
    unit_count = Column(Integer)  # For multi-family
    
    # Assessed values (stored in cents)
    assessed_value = Column(BigInteger)  # Total assessed value in cents
    land_value = Column(BigInteger)  # Land value in cents
    improvement_value = Column(BigInteger)  # Improvement value in cents
    
    # Estimated market value (calculated or from external source)
    estimated_market_value = Column(BigInteger)  # In cents
    
    # Investment analysis (from BatchLeads/PropStream etc)
    arv = Column(BigInteger)  # After Repair Value in cents
    arv_percentage = Column(Numeric(5, 2))  # Current value as % of ARV
    spread = Column(BigInteger)  # ARV - Current Value in cents
    
    # Loan/Mortgage summary (denormalized for quick filtering)
    total_loan_balance = Column(BigInteger)  # Total outstanding loans in cents
    ltv_percentage = Column(Numeric(5, 2))  # Loan to Value ratio
    
    # Geographic data
    latitude = Column(Numeric(10, 7))
    longitude = Column(Numeric(10, 7))
    location = Column(Geometry('POINT', srid=4326))
    
    # Neighborhood/subdivision
    subdivision = Column(String(255))
    neighborhood = Column(String(255))
    
    # Status flags
    is_vacant = Column(Boolean, default=False, index=True)
    is_owner_occupied = Column(Boolean, default=True)
    has_code_violations = Column(Boolean, default=False)
    is_tax_delinquent = Column(Boolean, default=False, index=True)
    
    # Foreclosure status
    is_in_foreclosure = Column(Boolean, default=False, index=True)
    foreclosure_status = Column(String(50))  # pre-foreclosure, auction, bank-owned, etc.
    foreclosure_auction_date = Column(Date)
    foreclosure_recording_date = Column(Date)
    foreclosure_document_type = Column(String(100))
    foreclosure_default_amount = Column(BigInteger)  # In cents
    
    # MLS/Listing status
    is_listed = Column(Boolean, default=False, index=True)
    mls_status = Column(String(50))  # active, pending, sold, expired, etc.
    mls_listing_date = Column(Date)
    mls_listing_price = Column(BigInteger)  # In cents
    mls_days_on_market = Column(Integer)
    
    # Last sale info (denormalized for quick access)
    last_sale_date = Column(Date)
    last_sale_price = Column(BigInteger)  # In cents
    
    # Additional data (for any unmapped fields)
    legal_description = Column(Text)
    zoning = Column(String(50))
    additional_data = Column(JSONB, default=dict)
    
    # Tags/Lists from external sources
    tags = Column(JSONB, default=list)  # ["tired_landlord", "high_equity", etc.]
    list_source = Column(String(100))  # Which list this came from
    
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

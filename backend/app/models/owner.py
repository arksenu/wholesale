from sqlalchemy import (
    Column, Integer, BigInteger, String, Boolean, DateTime, 
    Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class OwnerType(str, enum.Enum):
    INDIVIDUAL = "individual"
    CORPORATE = "corporate"  # LLC, Inc, Corp
    TRUST = "trust"
    ESTATE = "estate"
    GOVERNMENT = "government"
    UNKNOWN = "unknown"


class Owner(Base):
    __tablename__ = "owners"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Owner identification
    name = Column(String(255), nullable=False, index=True)
    name_normalized = Column(String(255), index=True)  # Lowercase, cleaned for matching
    
    # Owner type
    owner_type = Column(SQLEnum(OwnerType), default=OwnerType.INDIVIDUAL, index=True)
    
    # Mailing address
    mailing_address = Column(String(255))
    mailing_city = Column(String(100))
    mailing_state = Column(String(2))
    mailing_zip = Column(String(10))
    
    # Calculated flags
    is_absentee = Column(Boolean, default=False, index=True)
    is_out_of_state = Column(Boolean, default=False, index=True)
    
    # Portfolio info
    property_count = Column(Integer, default=1)
    total_portfolio_value = Column(BigInteger, default=0)  # In cents
    
    # Contact info (if available from public records or skip trace)
    phone = Column(String(20))  # Primary phone
    email = Column(String(255))  # Primary email
    
    # Multiple phones/emails from skip trace (BatchLeads format)
    # phones: [{"number": "123...", "type": "mobile", "dnc": false}, ...]
    phones = Column(JSONB, default=list)
    emails = Column(JSONB, default=list)  # [{"address": "...", "status": "valid"}, ...]
    
    # Additional flags
    is_litigator = Column(Boolean, default=False)  # Has litigation history
    do_not_contact = Column(Boolean, default=False)
    contact_obtained = Column(Boolean, default=False)
    
    # Additional data
    additional_data = Column(JSONB, default=dict)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    properties = relationship("Property", back_populates="owner")
    
    __table_args__ = (
        Index('idx_owner_mailing', 'mailing_city', 'mailing_state', 'mailing_zip'),
        Index('idx_owner_portfolio', 'property_count', 'total_portfolio_value'),
    )
    
    def __repr__(self):
        return f"<Owner {self.id}: {self.name}>"
    
    @property
    def full_mailing_address(self):
        parts = []
        if self.mailing_address:
            parts.append(self.mailing_address)
        if self.mailing_city:
            parts.append(self.mailing_city)
        if self.mailing_state:
            parts.append(self.mailing_state)
        if self.mailing_zip:
            parts.append(self.mailing_zip)
        return ", ".join(parts)
    
    @classmethod
    def normalize_name(cls, name: str) -> str:
        """Normalize owner name for matching"""
        if not name:
            return ""
        # Remove common suffixes and clean
        normalized = name.lower().strip()
        for suffix in [" llc", " inc", " corp", " ltd", " trust", " estate"]:
            normalized = normalized.replace(suffix, "")
        return normalized.strip()
    
    @classmethod
    def detect_owner_type(cls, name: str) -> OwnerType:
        """Detect owner type from name"""
        if not name:
            return OwnerType.UNKNOWN
        
        name_upper = name.upper()
        
        if any(indicator in name_upper for indicator in [" LLC", " INC", " CORP", " LP", " LLP", " COMPANY"]):
            return OwnerType.CORPORATE
        elif "TRUST" in name_upper:
            return OwnerType.TRUST
        elif "ESTATE" in name_upper or "DECEASED" in name_upper:
            return OwnerType.ESTATE
        elif any(indicator in name_upper for indicator in ["CITY OF", "COUNTY OF", "STATE OF", "HOUSING AUTHORITY"]):
            return OwnerType.GOVERNMENT
        else:
            return OwnerType.INDIVIDUAL

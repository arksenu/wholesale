from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime, Date,
    ForeignKey, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class LeadType(str, enum.Enum):
    SELLER = "seller"
    BUYER = "buyer"


class LeadStatus(str, enum.Enum):
    # Seller pipeline stages
    NEW = "new"
    ATTEMPTING_CONTACT = "attempting_contact"
    CONTACTED = "contacted"
    APPOINTMENT_SET = "appointment_set"
    OFFER_MADE = "offer_made"
    UNDER_CONTRACT = "under_contract"
    CLOSED = "closed"
    DEAD = "dead"
    DO_NOT_CONTACT = "do_not_contact"
    
    # Additional buyer stages
    VERIFIED = "verified"
    SENT_DEALS = "sent_deals"
    INTERESTED = "interested"
    INACTIVE = "inactive"


class Lead(Base):
    __tablename__ = "leads"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Lead type
    lead_type = Column(SQLEnum(LeadType), default=LeadType.SELLER, index=True)
    
    # Property reference (for seller leads)
    property_id = Column(BigInteger, ForeignKey("properties.id"), index=True)
    
    # Owner/Contact info
    owner_id = Column(BigInteger, ForeignKey("owners.id"), index=True)
    contact_name = Column(String(255))
    
    # Status
    status = Column(SQLEnum(LeadStatus), default=LeadStatus.NEW, index=True)
    
    # Source
    source = Column(String(100), index=True)  # e.g., "absentee_list", "tax_delinquent", "driving_for_dollars"
    
    # Skip trace data
    skip_trace_status = Column(String(20), default="none")  # none, pending, complete, failed
    skip_trace_data = Column(JSONB, default=dict)
    # Structure: {
    #   "phones": [{"number": "+1...", "type": "mobile", "carrier": "...", "status": "valid"}],
    #   "emails": [{"address": "...", "status": "valid"}],
    #   "additional_addresses": [...],
    #   "relatives": [{"name": "...", "relationship": "...", "phones": [...]}]
    # }
    skip_trace_date = Column(DateTime)
    
    # Contact tracking
    last_contact_date = Column(DateTime)
    next_follow_up_date = Column(Date, index=True)
    total_attempts = Column(Integer, default=0)
    
    # Notes
    notes = Column(Text)
    
    # Assignment
    assigned_to = Column(String(100))
    
    # For buyer leads - purchase criteria
    buyer_criteria = Column(JSONB, default=dict)
    # Structure: {
    #   "min_price": 50000, "max_price": 150000,
    #   "property_types": ["sfr", "multi_family"],
    #   "zip_codes": ["46201", "46202"],
    #   "min_beds": 2, "min_baths": 1,
    #   "cash_buyer": true
    # }
    
    # Buyer portfolio stats
    properties_purchased = Column(Integer, default=0)
    total_purchase_value = Column(BigInteger, default=0)  # In cents
    last_purchase_date = Column(Date)
    
    # Tags for filtering
    tags = Column(JSONB, default=list)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False, index=True)
    
    # Relationships
    linked_property = relationship("Property", back_populates="leads")
    owner = relationship("Owner")
    outreach_attempts = relationship("OutreachAttempt", back_populates="lead", order_by="desc(OutreachAttempt.timestamp)")
    seller_deals = relationship("Deal", back_populates="seller_lead", foreign_keys="Deal.seller_lead_id")
    buyer_deals = relationship("Deal", back_populates="buyer_lead", foreign_keys="Deal.buyer_lead_id")
    
    __table_args__ = (
        Index('idx_lead_status_type', 'lead_type', 'status'),
        Index('idx_lead_follow_up', 'next_follow_up_date'),
        Index('idx_lead_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Lead {self.id}: {self.lead_type.value} - {self.status.value}>"
    
    @property
    def has_phone(self) -> bool:
        """Check if lead has any phone numbers"""
        if not self.skip_trace_data:
            return False
        phones = self.skip_trace_data.get("phones", [])
        return len(phones) > 0
    
    @property
    def has_email(self) -> bool:
        """Check if lead has any email addresses"""
        if not self.skip_trace_data:
            return False
        emails = self.skip_trace_data.get("emails", [])
        return len(emails) > 0
    
    @property
    def primary_phone(self) -> str:
        """Get the primary (first) phone number"""
        if not self.skip_trace_data:
            return None
        phones = self.skip_trace_data.get("phones", [])
        return phones[0].get("number") if phones else None
    
    @property
    def primary_email(self) -> str:
        """Get the primary (first) email address"""
        if not self.skip_trace_data:
            return None
        emails = self.skip_trace_data.get("emails", [])
        return emails[0].get("address") if emails else None

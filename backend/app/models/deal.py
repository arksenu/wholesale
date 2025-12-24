from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime, Date,
    ForeignKey, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class DealStatus(str, enum.Enum):
    NEGOTIATING = "negotiating"
    UNDER_CONTRACT = "under_contract"
    ASSIGNED = "assigned"
    CLOSED = "closed"
    FELL_THROUGH = "fell_through"
    CANCELLED = "cancelled"


class Deal(Base):
    __tablename__ = "deals"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Property
    property_id = Column(BigInteger, ForeignKey("properties.id"), nullable=False, index=True)
    
    # Leads
    seller_lead_id = Column(BigInteger, ForeignKey("leads.id"), index=True)
    buyer_lead_id = Column(BigInteger, ForeignKey("leads.id"), index=True)
    
    # Deal terms (all amounts in cents)
    purchase_price = Column(BigInteger)  # Price we're buying from seller
    assignment_fee = Column(BigInteger)  # Our profit
    end_buyer_price = Column(BigInteger)  # Price buyer is paying
    
    # Earnest money
    earnest_money = Column(BigInteger)
    
    # Status
    status = Column(SQLEnum(DealStatus), default=DealStatus.NEGOTIATING, index=True)
    
    # Key dates
    offer_date = Column(Date)
    contract_date = Column(Date)
    inspection_deadline = Column(Date)
    financing_deadline = Column(Date)
    close_date = Column(Date, index=True)
    actual_close_date = Column(Date)
    
    # Title company
    title_company = Column(String(255))
    title_contact = Column(String(255))
    title_phone = Column(String(20))
    title_email = Column(String(255))
    
    # Notes
    notes = Column(Text)
    
    # Documents (stored as references)
    documents = Column(JSONB, default=list)
    # Structure: [{"name": "Purchase Agreement", "path": "...", "uploaded_at": "..."}]
    
    # Fall through reason
    fall_through_reason = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100))
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    linked_property = relationship("Property", back_populates="deals")
    seller_lead = relationship("Lead", back_populates="seller_deals", foreign_keys=[seller_lead_id])
    buyer_lead = relationship("Lead", back_populates="buyer_deals", foreign_keys=[buyer_lead_id])
    
    __table_args__ = (
        Index('idx_deal_status_date', 'status', 'close_date'),
    )
    
    def __repr__(self):
        return f"<Deal {self.id}: {self.status.value}>"
    
    @property
    def profit(self) -> int:
        """Calculate profit (assignment fee or spread)"""
        if self.assignment_fee:
            return self.assignment_fee
        if self.end_buyer_price and self.purchase_price:
            return self.end_buyer_price - self.purchase_price
        return 0
    
    @property
    def days_to_close(self) -> int:
        """Calculate days from offer to close"""
        if self.actual_close_date and self.offer_date:
            return (self.actual_close_date - self.offer_date).days
        return None

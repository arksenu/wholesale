from sqlalchemy import (
    Column, Integer, BigInteger, String, Boolean, DateTime, Date,
    ForeignKey, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class DeedType(str, enum.Enum):
    WARRANTY = "warranty"
    QUIT_CLAIM = "quit_claim"
    SPECIAL_WARRANTY = "special_warranty"
    GRANT = "grant"
    TRUSTEE = "trustee"
    EXECUTOR = "executor"
    ADMINISTRATOR = "administrator"
    TAX = "tax"
    SHERIFF = "sheriff"
    FORECLOSURE = "foreclosure"
    OTHER = "other"


class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Property reference
    property_id = Column(BigInteger, ForeignKey("properties.id"), nullable=False, index=True)
    parcel_id = Column(String(50), index=True)
    
    # Transaction details
    sale_date = Column(Date, index=True)
    recording_date = Column(Date)
    sale_price = Column(BigInteger)  # In cents
    
    # Document info
    document_number = Column(String(50))
    book = Column(String(20))
    page = Column(String(20))
    deed_type = Column(SQLEnum(DeedType))
    
    # Parties
    grantor = Column(String(255))  # Seller
    grantee = Column(String(255))  # Buyer
    
    # Calculated flags
    is_cash_purchase = Column(Boolean, default=False, index=True)
    is_arm_length = Column(Boolean, default=True)  # Arms-length transaction
    
    # Additional data
    additional_data = Column(JSONB, default=dict)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    property = relationship("Property", back_populates="transactions")
    
    __table_args__ = (
        Index('idx_transaction_date_price', 'sale_date', 'sale_price'),
        Index('idx_transaction_grantee', 'grantee'),
        Index('idx_transaction_grantor', 'grantor'),
    )
    
    def __repr__(self):
        return f"<Transaction {self.id}: {self.sale_date} - ${self.sale_price / 100 if self.sale_price else 0:,.0f}>"
    
    @classmethod
    def is_likely_cash(cls, sale_date, mortgages) -> bool:
        """
        Determine if transaction was likely cash based on mortgage recordings.
        A sale is considered cash if no mortgage was recorded within 30 days of sale.
        """
        if not sale_date or not mortgages:
            return True
        
        from datetime import timedelta
        
        sale_window_start = sale_date - timedelta(days=7)
        sale_window_end = sale_date + timedelta(days=30)
        
        for mortgage in mortgages:
            if mortgage.recording_date:
                if sale_window_start <= mortgage.recording_date <= sale_window_end:
                    return False
        
        return True

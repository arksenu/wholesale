from sqlalchemy import (
    Column, Integer, BigInteger, String, Boolean, DateTime, Date,
    ForeignKey, Numeric, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

from app.core.database import Base


class Mortgage(Base):
    __tablename__ = "mortgages"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Property reference
    property_id = Column(BigInteger, ForeignKey("properties.id"), nullable=False, index=True)
    parcel_id = Column(String(50), index=True)
    
    # Mortgage details
    recording_date = Column(Date, index=True)
    original_amount = Column(BigInteger)  # In cents
    
    # Lender info
    lender_name = Column(String(255), index=True)
    
    # Document info
    document_number = Column(String(50))
    book = Column(String(20))
    page = Column(String(20))
    
    # Loan terms (if available)
    loan_term_months = Column(Integer, default=360)  # Default 30 years
    interest_rate = Column(Numeric(5, 3))  # e.g., 6.500 for 6.5%
    loan_type = Column(String(50))  # FHA, VA, Conventional, etc.
    
    # Calculated
    estimated_remaining_balance = Column(BigInteger)  # In cents
    maturity_date = Column(Date)
    
    # Status
    is_released = Column(Boolean, default=False, index=True)
    release_date = Column(Date)
    
    # Additional data
    additional_data = Column(JSONB, default=dict)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    # Relationships
    property = relationship("Property", back_populates="mortgages")
    
    __table_args__ = (
        Index('idx_mortgage_lender', 'lender_name'),
        Index('idx_mortgage_amount', 'original_amount'),
    )
    
    def __repr__(self):
        return f"<Mortgage {self.id}: ${self.original_amount / 100 if self.original_amount else 0:,.0f}>"
    
    def calculate_remaining_balance(self, as_of_date: date = None) -> int:
        """
        Calculate estimated remaining balance using amortization.
        Returns balance in cents.
        """
        if not self.original_amount or not self.recording_date:
            return self.original_amount or 0
        
        if self.is_released:
            return 0
        
        if as_of_date is None:
            as_of_date = date.today()
        
        # Calculate months since origination
        months_elapsed = (
            (as_of_date.year - self.recording_date.year) * 12 + 
            (as_of_date.month - self.recording_date.month)
        )
        
        if months_elapsed <= 0:
            return self.original_amount
        
        # Default interest rate if not known (use 6% as estimate)
        rate = float(self.interest_rate) if self.interest_rate else 6.0
        monthly_rate = rate / 100 / 12
        
        term_months = self.loan_term_months or 360
        
        if months_elapsed >= term_months:
            return 0
        
        # Standard amortization formula
        principal = self.original_amount / 100  # Convert to dollars
        
        if monthly_rate > 0:
            # Calculate monthly payment
            monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** term_months) / ((1 + monthly_rate) ** term_months - 1)
            
            # Calculate remaining balance
            remaining = principal * ((1 + monthly_rate) ** term_months - (1 + monthly_rate) ** months_elapsed) / ((1 + monthly_rate) ** term_months - 1)
        else:
            # 0% interest - simple linear payoff
            remaining = principal * (1 - months_elapsed / term_months)
        
        return int(max(0, remaining * 100))  # Convert back to cents

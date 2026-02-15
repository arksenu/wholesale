from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class MortgageBase(BaseModel):
    parcel_id: str
    recording_date: Optional[date] = None
    original_amount: Optional[int] = None  # In cents
    
    lender_name: Optional[str] = None
    document_number: Optional[str] = None
    book: Optional[str] = None
    page: Optional[str] = None
    
    loan_term_months: int = 360
    interest_rate: Optional[Decimal] = None
    loan_type: Optional[str] = None


class MortgageCreate(MortgageBase):
    property_id: Optional[int] = None


class MortgageUpdate(BaseModel):
    is_released: Optional[bool] = None
    release_date: Optional[date] = None
    estimated_remaining_balance: Optional[int] = None


class MortgageResponse(MortgageBase):
    id: int
    property_id: int
    estimated_remaining_balance: Optional[int] = None
    maturity_date: Optional[date] = None
    is_released: bool = False
    release_date: Optional[date] = None
    
    created_at: datetime
    
    class Config:
        from_attributes = True

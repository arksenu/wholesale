from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

from app.models.transaction import DeedType


class TransactionBase(BaseModel):
    parcel_id: str
    sale_date: Optional[date] = None
    recording_date: Optional[date] = None
    sale_price: Optional[int] = None  # In cents
    
    document_number: Optional[str] = None
    book: Optional[str] = None
    page: Optional[str] = None
    deed_type: Optional[DeedType] = None
    
    grantor: Optional[str] = None
    grantee: Optional[str] = None


class TransactionCreate(TransactionBase):
    property_id: Optional[int] = None


class TransactionResponse(TransactionBase):
    id: int
    property_id: int
    is_cash_purchase: bool = False
    is_arm_length: bool = True
    
    created_at: datetime
    
    class Config:
        from_attributes = True

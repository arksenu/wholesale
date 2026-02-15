from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from app.models.owner import OwnerType


class OwnerBase(BaseModel):
    name: str
    owner_type: OwnerType = OwnerType.INDIVIDUAL
    
    mailing_address: Optional[str] = None
    mailing_city: Optional[str] = None
    mailing_state: Optional[str] = None
    mailing_zip: Optional[str] = None
    
    phone: Optional[str] = None
    email: Optional[str] = None


class OwnerCreate(OwnerBase):
    pass


class OwnerUpdate(BaseModel):
    name: Optional[str] = None
    owner_type: Optional[OwnerType] = None
    
    mailing_address: Optional[str] = None
    mailing_city: Optional[str] = None
    mailing_state: Optional[str] = None
    mailing_zip: Optional[str] = None
    
    phone: Optional[str] = None
    email: Optional[str] = None


class OwnerResponse(OwnerBase):
    id: int
    name_normalized: Optional[str] = None
    is_absentee: bool = False
    is_out_of_state: bool = False
    property_count: int = 1
    total_portfolio_value: int = 0
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

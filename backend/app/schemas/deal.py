from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal

from app.models.deal import DealStatus


class DealDocument(BaseModel):
    name: str
    path: str
    uploaded_at: datetime


class DealBase(BaseModel):
    purchase_price: Optional[int] = None  # In cents
    assignment_fee: Optional[int] = None
    end_buyer_price: Optional[int] = None
    earnest_money: Optional[int] = None
    
    offer_date: Optional[date] = None
    contract_date: Optional[date] = None
    inspection_deadline: Optional[date] = None
    financing_deadline: Optional[date] = None
    close_date: Optional[date] = None
    
    title_company: Optional[str] = None
    title_contact: Optional[str] = None
    title_phone: Optional[str] = None
    title_email: Optional[str] = None
    
    notes: Optional[str] = None


class DealCreate(DealBase):
    property_id: int
    seller_lead_id: Optional[int] = None
    buyer_lead_id: Optional[int] = None
    status: DealStatus = DealStatus.NEGOTIATING


class DealUpdate(BaseModel):
    status: Optional[DealStatus] = None
    
    purchase_price: Optional[int] = None
    assignment_fee: Optional[int] = None
    end_buyer_price: Optional[int] = None
    earnest_money: Optional[int] = None
    
    buyer_lead_id: Optional[int] = None
    
    offer_date: Optional[date] = None
    contract_date: Optional[date] = None
    inspection_deadline: Optional[date] = None
    financing_deadline: Optional[date] = None
    close_date: Optional[date] = None
    actual_close_date: Optional[date] = None
    
    title_company: Optional[str] = None
    title_contact: Optional[str] = None
    title_phone: Optional[str] = None
    title_email: Optional[str] = None
    
    notes: Optional[str] = None
    fall_through_reason: Optional[str] = None


class DealPropertySummary(BaseModel):
    id: int
    address: str
    city: Optional[str] = None
    zip_code: Optional[str] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[Decimal] = None
    sqft: Optional[int] = None
    
    class Config:
        from_attributes = True


class DealLeadSummary(BaseModel):
    id: int
    contact_name: Optional[str] = None
    primary_phone: Optional[str] = None
    primary_email: Optional[str] = None
    
    class Config:
        from_attributes = True


class DealResponse(DealBase):
    id: int
    status: DealStatus
    
    property: Optional[DealPropertySummary] = None
    seller_lead: Optional[DealLeadSummary] = None
    buyer_lead: Optional[DealLeadSummary] = None
    
    actual_close_date: Optional[date] = None
    fall_through_reason: Optional[str] = None
    
    documents: List[DealDocument] = []
    
    profit: int = 0
    days_to_close: Optional[int] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    
    class Config:
        from_attributes = True


class DealListResponse(BaseModel):
    items: List[DealResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DealFilters(BaseModel):
    statuses: Optional[List[DealStatus]] = None
    min_purchase_price: Optional[int] = None
    max_purchase_price: Optional[int] = None
    min_assignment_fee: Optional[int] = None
    
    close_date_after: Optional[date] = None
    close_date_before: Optional[date] = None
    
    search: Optional[str] = None
    
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"

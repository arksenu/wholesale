from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal

from app.models.lead import LeadType, LeadStatus


class PhoneEntry(BaseModel):
    number: str
    type: str = "unknown"  # mobile, landline, voip
    carrier: Optional[str] = None
    status: str = "unknown"  # valid, invalid, unknown


class EmailEntry(BaseModel):
    address: str
    status: str = "unknown"  # valid, invalid, unknown


class RelativeEntry(BaseModel):
    name: str
    relationship: Optional[str] = None
    phones: List[str] = []


class SkipTraceData(BaseModel):
    phones: List[PhoneEntry] = []
    emails: List[EmailEntry] = []
    additional_addresses: List[str] = []
    relatives: List[RelativeEntry] = []


class BuyerCriteria(BaseModel):
    min_price: Optional[int] = None  # In cents
    max_price: Optional[int] = None
    property_types: List[str] = []
    zip_codes: List[str] = []
    cities: List[str] = []
    min_beds: Optional[int] = None
    max_beds: Optional[int] = None
    min_baths: Optional[float] = None
    cash_buyer: bool = False
    notes: Optional[str] = None


class LeadBase(BaseModel):
    lead_type: LeadType = LeadType.SELLER
    contact_name: Optional[str] = None
    source: Optional[str] = None
    notes: Optional[str] = None
    assigned_to: Optional[str] = None
    tags: List[str] = []


class LeadCreate(LeadBase):
    property_id: Optional[int] = None
    owner_id: Optional[int] = None
    status: LeadStatus = LeadStatus.NEW
    skip_trace_data: Optional[SkipTraceData] = None
    buyer_criteria: Optional[BuyerCriteria] = None


class LeadUpdate(BaseModel):
    status: Optional[LeadStatus] = None
    contact_name: Optional[str] = None
    notes: Optional[str] = None
    assigned_to: Optional[str] = None
    tags: Optional[List[str]] = None
    next_follow_up_date: Optional[date] = None
    skip_trace_data: Optional[SkipTraceData] = None
    buyer_criteria: Optional[BuyerCriteria] = None


class LeadPropertySummary(BaseModel):
    id: int
    address: str
    city: Optional[str] = None
    zip_code: Optional[str] = None
    property_type: Optional[str] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[Decimal] = None
    sqft: Optional[int] = None
    estimated_market_value: Optional[int] = None
    estimated_equity: Optional[int] = None
    equity_percentage: Optional[Decimal] = None
    
    class Config:
        from_attributes = True


class LeadOwnerSummary(BaseModel):
    id: int
    name: str
    owner_type: str
    is_absentee: bool = False
    is_out_of_state: bool = False
    
    class Config:
        from_attributes = True


class OutreachSummary(BaseModel):
    id: int
    channel: str
    outcome: Optional[str] = None
    timestamp: datetime
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True


class LeadResponse(LeadBase):
    id: int
    status: LeadStatus
    
    property: Optional[LeadPropertySummary] = None
    owner: Optional[LeadOwnerSummary] = None
    
    skip_trace_status: str = "none"
    skip_trace_data: Optional[Dict[str, Any]] = None
    skip_trace_date: Optional[datetime] = None
    
    has_phone: bool = False
    has_email: bool = False
    primary_phone: Optional[str] = None
    primary_email: Optional[str] = None
    
    last_contact_date: Optional[datetime] = None
    next_follow_up_date: Optional[date] = None
    total_attempts: int = 0
    
    buyer_criteria: Optional[Dict[str, Any]] = None
    properties_purchased: int = 0
    total_purchase_value: int = 0
    last_purchase_date: Optional[date] = None
    
    outreach_attempts: Optional[List[OutreachSummary]] = None
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LeadListResponse(BaseModel):
    items: List[LeadResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class LeadFilters(BaseModel):
    """Filter options for leads"""
    
    lead_type: Optional[LeadType] = None
    statuses: Optional[List[LeadStatus]] = None
    sources: Optional[List[str]] = None
    
    # Skip trace filters
    has_phone: Optional[bool] = None
    has_email: Optional[bool] = None
    skip_trace_status: Optional[str] = None
    
    # Contact filters
    never_contacted: Optional[bool] = None
    needs_follow_up: Optional[bool] = None
    last_contact_before: Optional[date] = None
    last_contact_after: Optional[date] = None
    
    # Assignment
    assigned_to: Optional[str] = None
    unassigned: Optional[bool] = None
    
    # Tags
    tags: Optional[List[str]] = None
    
    # Property filters (for seller leads)
    zip_codes: Optional[List[str]] = None
    cities: Optional[List[str]] = None
    min_equity: Optional[int] = None
    max_equity: Optional[int] = None
    
    # Buyer filters
    is_cash_buyer: Optional[bool] = None
    min_properties_purchased: Optional[int] = None
    
    # Date filters
    created_after: Optional[date] = None
    created_before: Optional[date] = None
    
    # Search
    search: Optional[str] = None
    
    # Sorting
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"


class BulkLeadCreate(BaseModel):
    """Create leads from multiple properties"""
    property_ids: List[int]
    lead_type: LeadType = LeadType.SELLER
    source: Optional[str] = None
    assigned_to: Optional[str] = None
    tags: List[str] = []

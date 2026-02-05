from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

from app.models.property import PropertyType


class PropertyBase(BaseModel):
    parcel_id: str
    address: str
    city: Optional[str] = None
    state: str = "IN"
    zip_code: Optional[str] = None
    county: str = "Marion"
    
    property_type: Optional[PropertyType] = PropertyType.SFR
    bedrooms: Optional[int] = None
    bathrooms: Optional[Decimal] = None
    sqft: Optional[int] = None
    lot_size_sqft: Optional[int] = None
    lot_size_acres: Optional[Decimal] = None
    year_built: Optional[int] = None
    stories: Optional[int] = None
    
    # Values in cents
    assessed_value: Optional[int] = None
    land_value: Optional[int] = None
    improvement_value: Optional[int] = None
    estimated_market_value: Optional[int] = None
    
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    
    subdivision: Optional[str] = None
    neighborhood: Optional[str] = None
    
    is_vacant: bool = False
    has_code_violations: bool = False
    is_tax_delinquent: bool = False
    
    legal_description: Optional[str] = None
    zoning: Optional[str] = None


class PropertyCreate(PropertyBase):
    owner_name: Optional[str] = None
    owner_mailing_address: Optional[str] = None
    owner_mailing_city: Optional[str] = None
    owner_mailing_state: Optional[str] = None
    owner_mailing_zip: Optional[str] = None


class PropertyUpdate(BaseModel):
    address: Optional[str] = None
    city: Optional[str] = None
    zip_code: Optional[str] = None
    
    property_type: Optional[PropertyType] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[Decimal] = None
    sqft: Optional[int] = None
    lot_size_sqft: Optional[int] = None
    year_built: Optional[int] = None
    
    assessed_value: Optional[int] = None
    estimated_market_value: Optional[int] = None
    
    is_vacant: Optional[bool] = None
    has_code_violations: Optional[bool] = None
    is_tax_delinquent: Optional[bool] = None


class OwnerPhone(BaseModel):
    number: str
    type: Optional[str] = None
    dnc: Optional[bool] = False

class OwnerEmail(BaseModel):
    address: str
    status: Optional[str] = None

class OwnerSummary(BaseModel):
    id: int
    name: str
    owner_type: str
    is_absentee: bool
    is_out_of_state: bool
    mailing_address: Optional[str] = None
    mailing_city: Optional[str] = None
    mailing_state: Optional[str] = None
    mailing_zip: Optional[str] = None
    property_count: int = 1
    phone: Optional[str] = None
    email: Optional[str] = None
    phones: Optional[List[OwnerPhone]] = None
    emails: Optional[List[OwnerEmail]] = None
    is_litigator: Optional[bool] = False
    contact_obtained: Optional[bool] = False
    
    class Config:
        from_attributes = True


class TransactionSummary(BaseModel):
    id: int
    sale_date: Optional[date] = None
    sale_price: Optional[int] = None
    deed_type: Optional[str] = None
    grantor: Optional[str] = None
    grantee: Optional[str] = None
    is_cash_purchase: bool = False
    
    class Config:
        from_attributes = True


class MortgageSummary(BaseModel):
    id: int
    recording_date: Optional[date] = None
    original_amount: Optional[int] = None
    estimated_remaining_balance: Optional[int] = None
    lender_name: Optional[str] = None
    is_released: bool = False
    
    class Config:
        from_attributes = True


class PropertyResponse(PropertyBase):
    id: int
    
    # Additional property details
    property_type_detail: Optional[str] = None
    unit_count: Optional[int] = None
    is_owner_occupied: Optional[bool] = None
    
    # Calculated fields
    estimated_equity: Optional[int] = None
    equity_percentage: Optional[Decimal] = None
    years_owned: Optional[Decimal] = None
    is_free_and_clear: bool = False
    
    # Investment analysis
    arv: Optional[int] = None
    arv_percentage: Optional[Decimal] = None
    spread: Optional[int] = None
    total_loan_balance: Optional[int] = None
    ltv_percentage: Optional[Decimal] = None
    
    # Last sale info
    last_sale_date: Optional[date] = None
    last_sale_price: Optional[int] = None
    
    # Foreclosure
    is_in_foreclosure: bool = False
    foreclosure_status: Optional[str] = None
    foreclosure_auction_date: Optional[date] = None
    foreclosure_recording_date: Optional[date] = None
    
    # MLS listing
    is_listed: bool = False
    mls_status: Optional[str] = None
    mls_listing_date: Optional[date] = None
    mls_listing_price: Optional[int] = None
    mls_days_on_market: Optional[int] = None
    
    # Tags/Source
    tags: Optional[List[str]] = None
    list_source: Optional[str] = None
    
    # Related data
    owner: Optional[OwnerSummary] = None
    transactions: Optional[List[TransactionSummary]] = None
    mortgages: Optional[List[MortgageSummary]] = None
    
    # Metadata
    data_source: Optional[str] = None
    last_updated: Optional[datetime] = None
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PropertyListResponse(BaseModel):
    items: List[PropertyResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PropertyFilters(BaseModel):
    """Comprehensive filter options for properties"""
    
    # Quick filters (checkboxes)
    is_absentee: Optional[bool] = None
    is_out_of_state_absentee: Optional[bool] = None
    is_owner_occupied: Optional[bool] = None
    is_vacant: Optional[bool] = None
    is_high_equity: Optional[bool] = None  # >40% equity
    is_free_and_clear: Optional[bool] = None
    has_unknown_equity: Optional[bool] = None
    is_tax_delinquent: Optional[bool] = None
    is_pre_foreclosure: Optional[bool] = None
    has_code_violations: Optional[bool] = None
    is_inherited: Optional[bool] = None
    is_corporate_owned: Optional[bool] = None
    is_trust_owned: Optional[bool] = None
    is_individual_owner: Optional[bool] = None
    is_tired_landlord: Optional[bool] = None
    
    # Exclude filters
    exclude_recently_sold: Optional[int] = None  # Days
    exclude_active_listings: Optional[bool] = None
    
    # Range filters (values in cents)
    min_estimated_value: Optional[int] = None
    max_estimated_value: Optional[int] = None
    min_assessed_value: Optional[int] = None
    max_assessed_value: Optional[int] = None
    min_equity: Optional[int] = None
    max_equity: Optional[int] = None
    min_equity_percent: Optional[int] = None
    max_equity_percent: Optional[int] = None
    
    min_bedrooms: Optional[int] = None
    max_bedrooms: Optional[int] = None
    min_bathrooms: Optional[float] = None
    max_bathrooms: Optional[float] = None
    min_sqft: Optional[int] = None
    max_sqft: Optional[int] = None
    min_lot_size: Optional[int] = None
    max_lot_size: Optional[int] = None
    min_year_built: Optional[int] = None
    max_year_built: Optional[int] = None
    min_years_owned: Optional[float] = None
    max_years_owned: Optional[float] = None
    min_last_sale_price: Optional[int] = None
    max_last_sale_price: Optional[int] = None
    
    # Location filters
    zip_codes: Optional[List[str]] = None
    cities: Optional[List[str]] = None
    neighborhoods: Optional[List[str]] = None
    subdivisions: Optional[List[str]] = None
    
    # Property type filter
    property_types: Optional[List[PropertyType]] = None
    
    # Owner type filter
    owner_types: Optional[List[str]] = None
    
    # Geographic filters
    center_lat: Optional[float] = None
    center_lng: Optional[float] = None
    radius_miles: Optional[float] = None
    polygon: Optional[List[List[float]]] = None  # [[lng, lat], ...]
    
    # Search
    search: Optional[str] = None  # Full-text search on address, owner name
    
    # Sorting
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"

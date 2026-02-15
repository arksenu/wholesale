from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import math

from app.core.database import get_db
from app.services.property_service import PropertyService
from app.schemas.property import (
    PropertyCreate, PropertyUpdate, PropertyResponse, 
    PropertyListResponse, PropertyFilters
)
from app.models.property import PropertyType

router = APIRouter()


@router.get("", response_model=PropertyListResponse)
def list_properties(
    # Pagination
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    
    # Quick filters
    is_absentee: Optional[bool] = None,
    is_out_of_state_absentee: Optional[bool] = None,
    is_owner_occupied: Optional[bool] = None,
    is_vacant: Optional[bool] = None,
    is_high_equity: Optional[bool] = None,
    is_free_and_clear: Optional[bool] = None,
    has_unknown_equity: Optional[bool] = None,
    is_tax_delinquent: Optional[bool] = None,
    has_code_violations: Optional[bool] = None,
    is_corporate_owned: Optional[bool] = None,
    is_trust_owned: Optional[bool] = None,
    is_individual_owner: Optional[bool] = None,
    is_tired_landlord: Optional[bool] = None,
    
    # Value filters
    min_estimated_value: Optional[int] = None,
    max_estimated_value: Optional[int] = None,
    min_assessed_value: Optional[int] = None,
    max_assessed_value: Optional[int] = None,
    min_equity: Optional[int] = None,
    max_equity: Optional[int] = None,
    min_equity_percent: Optional[int] = None,
    max_equity_percent: Optional[int] = None,
    
    # Property filters
    min_bedrooms: Optional[int] = None,
    max_bedrooms: Optional[int] = None,
    min_bathrooms: Optional[float] = None,
    max_bathrooms: Optional[float] = None,
    min_sqft: Optional[int] = None,
    max_sqft: Optional[int] = None,
    min_year_built: Optional[int] = None,
    max_year_built: Optional[int] = None,
    min_years_owned: Optional[float] = None,
    max_years_owned: Optional[float] = None,
    
    # Location filters
    zip_codes: Optional[str] = None,  # Comma-separated
    cities: Optional[str] = None,  # Comma-separated
    property_types: Optional[str] = None,  # Comma-separated
    
    # Geographic filters
    center_lat: Optional[float] = None,
    center_lng: Optional[float] = None,
    radius_miles: Optional[float] = None,
    
    # Search
    search: Optional[str] = None,
    
    # Sorting
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    
    db: Session = Depends(get_db)
):
    """List properties with comprehensive filtering"""
    service = PropertyService(db)
    
    # Build filters object
    filters = PropertyFilters(
        is_absentee=is_absentee,
        is_out_of_state_absentee=is_out_of_state_absentee,
        is_owner_occupied=is_owner_occupied,
        is_vacant=is_vacant,
        is_high_equity=is_high_equity,
        is_free_and_clear=is_free_and_clear,
        has_unknown_equity=has_unknown_equity,
        is_tax_delinquent=is_tax_delinquent,
        has_code_violations=has_code_violations,
        is_corporate_owned=is_corporate_owned,
        is_trust_owned=is_trust_owned,
        is_individual_owner=is_individual_owner,
        is_tired_landlord=is_tired_landlord,
        min_estimated_value=min_estimated_value,
        max_estimated_value=max_estimated_value,
        min_assessed_value=min_assessed_value,
        max_assessed_value=max_assessed_value,
        min_equity=min_equity,
        max_equity=max_equity,
        min_equity_percent=min_equity_percent,
        max_equity_percent=max_equity_percent,
        min_bedrooms=min_bedrooms,
        max_bedrooms=max_bedrooms,
        min_bathrooms=min_bathrooms,
        max_bathrooms=max_bathrooms,
        min_sqft=min_sqft,
        max_sqft=max_sqft,
        min_year_built=min_year_built,
        max_year_built=max_year_built,
        min_years_owned=min_years_owned,
        max_years_owned=max_years_owned,
        zip_codes=zip_codes.split(",") if zip_codes else None,
        cities=cities.split(",") if cities else None,
        property_types=[PropertyType(t) for t in property_types.split(",")] if property_types else None,
        center_lat=center_lat,
        center_lng=center_lng,
        radius_miles=radius_miles,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    properties, total = service.list(filters, page, page_size)
    
    return PropertyListResponse(
        items=properties,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.get("/filter-options")
def get_filter_options(db: Session = Depends(get_db)):
    """Get available filter options (zip codes, cities, etc.)"""
    service = PropertyService(db)
    return service.get_filter_options()


@router.get("/{property_id}", response_model=PropertyResponse)
def get_property(property_id: int, db: Session = Depends(get_db)):
    """Get property details by ID"""
    service = PropertyService(db)
    property = service.get(property_id)
    
    if not property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return property


@router.post("", response_model=PropertyResponse)
def create_property(data: PropertyCreate, db: Session = Depends(get_db)):
    """Create a new property"""
    service = PropertyService(db)
    return service.create(data)


@router.patch("/{property_id}", response_model=PropertyResponse)
def update_property(
    property_id: int, 
    data: PropertyUpdate, 
    db: Session = Depends(get_db)
):
    """Update a property"""
    service = PropertyService(db)
    property = service.update(property_id, data)
    
    if not property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return property


@router.delete("/{property_id}")
def delete_property(property_id: int, db: Session = Depends(get_db)):
    """Delete a property (soft delete)"""
    service = PropertyService(db)
    
    if not service.delete(property_id):
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"status": "deleted"}


@router.post("/export")
def export_properties(
    filters: PropertyFilters,
    format: str = Query("csv", regex="^(csv|xlsx)$"),
    db: Session = Depends(get_db)
):
    """Export filtered properties to CSV/Excel"""
    service = PropertyService(db)
    properties, _ = service.list(filters, page=1, page_size=10000)
    
    # TODO: Generate and return file
    return {
        "status": "export_initiated",
        "count": len(properties),
        "format": format
    }


@router.post("/recalculate-fields")
def recalculate_fields(db: Session = Depends(get_db)):
    """Recalculate equity and status fields for all properties"""
    service = PropertyService(db)
    count = service.recalculate_all_fields()
    
    return {
        "status": "success",
        "properties_updated": count
    }

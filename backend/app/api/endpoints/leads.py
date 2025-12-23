from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import math

from app.core.database import get_db
from app.services.lead_service import LeadService
from app.schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse, LeadListResponse,
    LeadFilters, BulkLeadCreate, SkipTraceData
)
from app.schemas.outreach import OutreachCreate, OutreachResponse, QuickLogRequest
from app.models.lead import LeadType, LeadStatus
from app.models.outreach import OutreachOutcome

router = APIRouter()


@router.get("/sellers", response_model=LeadListResponse)
def list_seller_leads(
    # Pagination
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    
    # Status filter
    statuses: Optional[str] = None,  # Comma-separated
    sources: Optional[str] = None,
    
    # Skip trace filters
    has_phone: Optional[bool] = None,
    has_email: Optional[bool] = None,
    skip_trace_status: Optional[str] = None,
    
    # Contact filters
    never_contacted: Optional[bool] = None,
    needs_follow_up: Optional[bool] = None,
    
    # Property filters
    zip_codes: Optional[str] = None,
    cities: Optional[str] = None,
    min_equity: Optional[int] = None,
    max_equity: Optional[int] = None,
    
    # Assignment
    assigned_to: Optional[str] = None,
    unassigned: Optional[bool] = None,
    
    # Tags
    tags: Optional[str] = None,
    
    # Search
    search: Optional[str] = None,
    
    # Sorting
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    
    db: Session = Depends(get_db)
):
    """List seller leads with filters"""
    service = LeadService(db)
    
    filters = LeadFilters(
        lead_type=LeadType.SELLER,
        statuses=[LeadStatus(s) for s in statuses.split(",")] if statuses else None,
        sources=sources.split(",") if sources else None,
        has_phone=has_phone,
        has_email=has_email,
        skip_trace_status=skip_trace_status,
        never_contacted=never_contacted,
        needs_follow_up=needs_follow_up,
        zip_codes=zip_codes.split(",") if zip_codes else None,
        cities=cities.split(",") if cities else None,
        min_equity=min_equity,
        max_equity=max_equity,
        assigned_to=assigned_to,
        unassigned=unassigned,
        tags=tags.split(",") if tags else None,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    leads, total = service.list(filters, page, page_size)
    
    return LeadListResponse(
        items=leads,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.get("/buyers", response_model=LeadListResponse)
def list_buyer_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    statuses: Optional[str] = None,
    is_cash_buyer: Optional[bool] = None,
    min_properties_purchased: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    db: Session = Depends(get_db)
):
    """List buyer leads with filters"""
    service = LeadService(db)
    
    filters = LeadFilters(
        lead_type=LeadType.BUYER,
        statuses=[LeadStatus(s) for s in statuses.split(",")] if statuses else None,
        is_cash_buyer=is_cash_buyer,
        min_properties_purchased=min_properties_purchased,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    leads, total = service.list(filters, page, page_size)
    
    return LeadListResponse(
        items=leads,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.get("/pipeline-counts")
def get_pipeline_counts(
    lead_type: LeadType = LeadType.SELLER,
    db: Session = Depends(get_db)
):
    """Get counts for each pipeline stage"""
    service = LeadService(db)
    return service.get_pipeline_counts(lead_type)


@router.get("/follow-ups-due")
def get_follow_ups_due(
    days_ahead: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get leads with follow-ups due"""
    service = LeadService(db)
    leads = service.get_follow_ups_due(days_ahead)
    return {"leads": leads, "count": len(leads)}


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get lead details by ID"""
    service = LeadService(db)
    lead = service.get(lead_id)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return lead


@router.post("", response_model=LeadResponse)
def create_lead(data: LeadCreate, db: Session = Depends(get_db)):
    """Create a new lead"""
    service = LeadService(db)
    return service.create(data)


@router.post("/bulk", response_model=List[LeadResponse])
def create_leads_bulk(data: BulkLeadCreate, db: Session = Depends(get_db)):
    """Create leads from multiple properties"""
    service = LeadService(db)
    return service.create_bulk(data)


@router.patch("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, data: LeadUpdate, db: Session = Depends(get_db)):
    """Update a lead"""
    service = LeadService(db)
    lead = service.update(lead_id, data)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return lead


@router.delete("/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    """Delete a lead (soft delete)"""
    service = LeadService(db)
    
    if not service.delete(lead_id):
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return {"status": "deleted"}


@router.post("/{lead_id}/skip-trace")
def update_skip_trace(
    lead_id: int,
    data: SkipTraceData,
    db: Session = Depends(get_db)
):
    """Update skip trace data for a lead"""
    service = LeadService(db)
    lead = service.update(lead_id, LeadUpdate(skip_trace_data=data))
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return {"status": "updated", "lead_id": lead_id}


@router.get("/{lead_id}/activities", response_model=List[OutreachResponse])
def get_lead_activities(lead_id: int, db: Session = Depends(get_db)):
    """Get outreach activities for a lead"""
    service = LeadService(db)
    lead = service.get(lead_id)
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return lead.outreach_attempts


@router.post("/{lead_id}/activities", response_model=OutreachResponse)
def log_activity(
    lead_id: int,
    data: OutreachCreate,
    db: Session = Depends(get_db)
):
    """Log an outreach activity"""
    service = LeadService(db)
    
    try:
        return service.log_outreach(lead_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{lead_id}/quick-log", response_model=OutreachResponse)
def quick_log_activity(
    lead_id: int,
    data: QuickLogRequest,
    db: Session = Depends(get_db)
):
    """Quick log an activity with minimal info"""
    from datetime import datetime, timedelta
    
    follow_up_date = None
    if data.schedule_follow_up_days:
        follow_up_date = datetime.now() + timedelta(days=data.schedule_follow_up_days)
    
    outreach_data = OutreachCreate(
        channel=data.channel,
        outcome=data.outcome,
        notes=data.notes,
        follow_up_date=follow_up_date,
    )
    
    service = LeadService(db)
    
    try:
        return service.log_outreach(lead_id, outreach_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

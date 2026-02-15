from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import math

from app.core.database import get_db
from app.services.deal_service import DealService
from app.schemas.deal import (
    DealCreate, DealUpdate, DealResponse, DealListResponse, DealFilters
)
from app.models.deal import DealStatus

router = APIRouter()


@router.get("", response_model=DealListResponse)
def list_deals(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    statuses: Optional[str] = None,  # Comma-separated
    min_purchase_price: Optional[int] = None,
    max_purchase_price: Optional[int] = None,
    min_assignment_fee: Optional[int] = None,
    close_date_after: Optional[date] = None,
    close_date_before: Optional[date] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    sort_order: Optional[str] = "desc",
    db: Session = Depends(get_db)
):
    """List deals with filters"""
    service = DealService(db)
    
    filters = DealFilters(
        statuses=[DealStatus(s) for s in statuses.split(",")] if statuses else None,
        min_purchase_price=min_purchase_price,
        max_purchase_price=max_purchase_price,
        min_assignment_fee=min_assignment_fee,
        close_date_after=close_date_after,
        close_date_before=close_date_before,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    deals, total = service.list(filters, page, page_size)
    
    return DealListResponse(
        items=deals,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 1
    )


@router.get("/pipeline-counts")
def get_pipeline_counts(db: Session = Depends(get_db)):
    """Get counts for each deal stage"""
    service = DealService(db)
    return service.get_pipeline_counts()


@router.get("/metrics")
def get_deal_metrics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get deal metrics for a date range"""
    service = DealService(db)
    return service.get_metrics(start_date, end_date)


@router.get("/{deal_id}", response_model=DealResponse)
def get_deal(deal_id: int, db: Session = Depends(get_db)):
    """Get deal details by ID"""
    service = DealService(db)
    deal = service.get(deal_id)
    
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    return deal


@router.post("", response_model=DealResponse)
def create_deal(data: DealCreate, db: Session = Depends(get_db)):
    """Create a new deal"""
    service = DealService(db)
    return service.create(data)


@router.patch("/{deal_id}", response_model=DealResponse)
def update_deal(deal_id: int, data: DealUpdate, db: Session = Depends(get_db)):
    """Update a deal"""
    service = DealService(db)
    deal = service.update(deal_id, data)
    
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    return deal


@router.delete("/{deal_id}")
def delete_deal(deal_id: int, db: Session = Depends(get_db)):
    """Delete a deal (soft delete)"""
    service = DealService(db)
    
    if not service.delete(deal_id):
        raise HTTPException(status_code=404, detail="Deal not found")
    
    return {"status": "deleted"}

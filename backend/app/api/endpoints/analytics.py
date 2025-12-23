from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.core.database import get_db
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """Get comprehensive dashboard metrics"""
    service = AnalyticsService(db)
    return service.get_dashboard_metrics()


@router.get("/sellers")
def get_seller_metrics(db: Session = Depends(get_db)):
    """Get seller lead metrics"""
    service = AnalyticsService(db)
    return service._get_seller_lead_metrics()


@router.get("/buyers")
def get_buyer_metrics(db: Session = Depends(get_db)):
    """Get buyer lead metrics"""
    service = AnalyticsService(db)
    return service._get_buyer_lead_metrics()


@router.get("/deals")
def get_deal_metrics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """Get deal metrics for a date range"""
    from app.services.deal_service import DealService
    service = DealService(db)
    return service.get_metrics(start_date, end_date)


@router.get("/properties")
def get_property_metrics(db: Session = Depends(get_db)):
    """Get property metrics"""
    service = AnalyticsService(db)
    return service._get_property_metrics()


@router.get("/outreach")
def get_outreach_metrics(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get outreach activity metrics"""
    service = AnalyticsService(db)
    return service._get_outreach_metrics(days)


@router.get("/heatmap")
def get_geographic_heatmap(db: Session = Depends(get_db)):
    """Get data for geographic heatmap"""
    service = AnalyticsService(db)
    return service.get_geographic_heatmap()

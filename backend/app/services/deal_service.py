from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional, Tuple
from datetime import datetime, date

from app.models import Deal, Lead, Property
from app.models.deal import DealStatus
from app.models.lead import LeadStatus
from app.schemas.deal import DealCreate, DealUpdate, DealFilters


class DealService:
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, deal_id: int) -> Optional[Deal]:
        """Get deal by ID with related data"""
        return (
            self.db.query(Deal)
            .options(
                joinedload(Deal.linked_property),
                joinedload(Deal.seller_lead),
                joinedload(Deal.buyer_lead),
            )
            .filter(Deal.id == deal_id, Deal.is_deleted == False)
            .first()
        )
    
    def list(
        self,
        filters: DealFilters = None,
        page: int = 1,
        page_size: int = 50
    ) -> Tuple[List[Deal], int]:
        """List deals with filters"""
        query = (
            self.db.query(Deal)
            .options(
                joinedload(Deal.linked_property),
                joinedload(Deal.seller_lead),
                joinedload(Deal.buyer_lead),
            )
            .filter(Deal.is_deleted == False)
        )
        
        if filters:
            query = self._apply_filters(query, filters)
        
        # Get total count
        total = query.count()
        
        # Apply sorting
        sort_by = filters.sort_by if filters else "created_at"
        sort_order = filters.sort_order if filters else "desc"
        query = self._apply_sorting(query, sort_by, sort_order)
        
        # Apply pagination
        offset = (page - 1) * page_size
        deals = query.offset(offset).limit(page_size).all()
        
        return deals, total
    
    def _apply_filters(self, query, filters: DealFilters):
        """Apply filters to query"""
        
        if filters.statuses:
            query = query.filter(Deal.status.in_(filters.statuses))
        
        if filters.min_purchase_price:
            query = query.filter(Deal.purchase_price >= filters.min_purchase_price)
        if filters.max_purchase_price:
            query = query.filter(Deal.purchase_price <= filters.max_purchase_price)
        
        if filters.min_assignment_fee:
            query = query.filter(Deal.assignment_fee >= filters.min_assignment_fee)
        
        if filters.close_date_after:
            query = query.filter(Deal.close_date >= filters.close_date_after)
        if filters.close_date_before:
            query = query.filter(Deal.close_date <= filters.close_date_before)
        
        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.join(Property).filter(
                Property.address.ilike(search_term)
            )
        
        return query
    
    def _apply_sorting(self, query, sort_by: str = None, sort_order: str = "desc"):
        """Apply sorting to query"""
        sort_columns = {
            "created_at": Deal.created_at,
            "close_date": Deal.close_date,
            "purchase_price": Deal.purchase_price,
            "assignment_fee": Deal.assignment_fee,
            "status": Deal.status,
        }
        
        column = sort_columns.get(sort_by, Deal.created_at)
        
        if sort_order == "asc":
            return query.order_by(column.asc())
        return query.order_by(column.desc())
    
    def create(self, data: DealCreate) -> Deal:
        """Create a new deal"""
        deal = Deal(**data.model_dump())
        
        self.db.add(deal)
        
        # Update related leads status
        if data.seller_lead_id:
            seller_lead = self.db.query(Lead).filter(Lead.id == data.seller_lead_id).first()
            if seller_lead:
                seller_lead.status = LeadStatus.UNDER_CONTRACT
        
        self.db.commit()
        self.db.refresh(deal)
        
        return deal
    
    def update(self, deal_id: int, data: DealUpdate) -> Optional[Deal]:
        """Update a deal"""
        deal = self.get(deal_id)
        if not deal:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(deal, field, value)
        
        deal.updated_at = datetime.utcnow()
        
        # Update lead statuses based on deal status
        if data.status:
            if data.status == DealStatus.CLOSED:
                if deal.seller_lead:
                    deal.seller_lead.status = LeadStatus.CLOSED
                if deal.buyer_lead:
                    deal.buyer_lead.status = LeadStatus.CLOSED
            elif data.status == DealStatus.FELL_THROUGH:
                if deal.seller_lead:
                    deal.seller_lead.status = LeadStatus.CONTACTED
        
        self.db.commit()
        self.db.refresh(deal)
        
        return deal
    
    def delete(self, deal_id: int) -> bool:
        """Soft delete a deal"""
        deal = self.get(deal_id)
        if not deal:
            return False
        
        deal.is_deleted = True
        self.db.commit()
        return True
    
    def get_pipeline_counts(self) -> dict:
        """Get counts for each deal stage"""
        counts = (
            self.db.query(Deal.status, func.count(Deal.id))
            .filter(Deal.is_deleted == False)
            .group_by(Deal.status)
            .all()
        )
        
        return {status.value: count for status, count in counts}
    
    def get_metrics(
        self,
        start_date: date = None,
        end_date: date = None
    ) -> dict:
        """Get deal metrics for a date range"""
        query = self.db.query(Deal).filter(Deal.is_deleted == False)
        
        if start_date:
            query = query.filter(Deal.actual_close_date >= start_date)
        if end_date:
            query = query.filter(Deal.actual_close_date <= end_date)
        
        closed_deals = query.filter(Deal.status == DealStatus.CLOSED).all()
        
        total_assignment_fees = sum(d.assignment_fee or 0 for d in closed_deals)
        avg_assignment_fee = total_assignment_fees / len(closed_deals) if closed_deals else 0
        
        avg_days_to_close = None
        days_list = [d.days_to_close for d in closed_deals if d.days_to_close]
        if days_list:
            avg_days_to_close = sum(days_list) / len(days_list)
        
        return {
            "total_closed": len(closed_deals),
            "total_assignment_fees": total_assignment_fees,
            "average_assignment_fee": avg_assignment_fee,
            "average_days_to_close": avg_days_to_close,
        }

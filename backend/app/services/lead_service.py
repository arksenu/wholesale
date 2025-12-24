from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from typing import List, Optional, Tuple
from datetime import datetime, date, timedelta

from app.models import Lead, Property, Owner, OutreachAttempt
from app.models.lead import LeadType, LeadStatus
from app.models.outreach import OutreachChannel, OutreachOutcome
from app.schemas.lead import LeadCreate, LeadUpdate, LeadFilters, BulkLeadCreate
from app.schemas.outreach import OutreachCreate


class LeadService:
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, lead_id: int) -> Optional[Lead]:
        """Get lead by ID with related data"""
        return (
            self.db.query(Lead)
            .options(
                joinedload(Lead.linked_property).joinedload(Property.owner),
                joinedload(Lead.owner),
                joinedload(Lead.outreach_attempts),
            )
            .filter(Lead.id == lead_id, Lead.is_deleted == False)
            .first()
        )
    
    def list(
        self,
        filters: LeadFilters,
        page: int = 1,
        page_size: int = 50
    ) -> Tuple[List[Lead], int]:
        """List leads with filters"""
        query = (
            self.db.query(Lead)
            .options(
                joinedload(Lead.linked_property),
                joinedload(Lead.owner),
            )
            .filter(Lead.is_deleted == False)
        )
        
        # Apply filters
        query = self._apply_filters(query, filters)
        
        # Get total count
        total = query.count()
        
        # Apply sorting
        query = self._apply_sorting(query, filters.sort_by, filters.sort_order)
        
        # Apply pagination
        offset = (page - 1) * page_size
        leads = query.offset(offset).limit(page_size).all()
        
        return leads, total
    
    def _apply_filters(self, query, filters: LeadFilters):
        """Apply all filters to query"""
        
        # Lead type
        if filters.lead_type:
            query = query.filter(Lead.lead_type == filters.lead_type)
        
        # Status
        if filters.statuses:
            query = query.filter(Lead.status.in_(filters.statuses))
        
        # Source
        if filters.sources:
            query = query.filter(Lead.source.in_(filters.sources))
        
        # Skip trace filters
        if filters.has_phone is True:
            query = query.filter(
                Lead.skip_trace_data.op('->>')('phones') != '[]',
                Lead.skip_trace_data.op('->>')('phones') != None
            )
        elif filters.has_phone is False:
            query = query.filter(
                or_(
                    Lead.skip_trace_data.op('->>')('phones') == '[]',
                    Lead.skip_trace_data == None
                )
            )
        
        if filters.has_email is True:
            query = query.filter(
                Lead.skip_trace_data.op('->>')('emails') != '[]',
                Lead.skip_trace_data.op('->>')('emails') != None
            )
        
        if filters.skip_trace_status:
            query = query.filter(Lead.skip_trace_status == filters.skip_trace_status)
        
        # Contact filters
        if filters.never_contacted is True:
            query = query.filter(Lead.total_attempts == 0)
        
        if filters.needs_follow_up is True:
            query = query.filter(
                Lead.next_follow_up_date <= date.today(),
                Lead.status.notin_([LeadStatus.DEAD, LeadStatus.DO_NOT_CONTACT, LeadStatus.CLOSED])
            )
        
        if filters.last_contact_before:
            query = query.filter(Lead.last_contact_date < filters.last_contact_before)
        if filters.last_contact_after:
            query = query.filter(Lead.last_contact_date >= filters.last_contact_after)
        
        # Assignment
        if filters.assigned_to:
            query = query.filter(Lead.assigned_to == filters.assigned_to)
        if filters.unassigned is True:
            query = query.filter(Lead.assigned_to == None)
        
        # Tags
        if filters.tags:
            for tag in filters.tags:
                query = query.filter(Lead.tags.contains([tag]))
        
        # Property-related filters
        if filters.zip_codes:
            query = query.join(Property).filter(Property.zip_code.in_(filters.zip_codes))
        if filters.cities:
            query = query.join(Property).filter(Property.city.in_(filters.cities))
        
        if filters.min_equity:
            query = query.join(Property).filter(Property.estimated_equity >= filters.min_equity)
        if filters.max_equity:
            query = query.join(Property).filter(Property.estimated_equity <= filters.max_equity)
        
        # Buyer filters
        if filters.is_cash_buyer is True:
            query = query.filter(
                Lead.buyer_criteria.op('->>')('cash_buyer') == 'true'
            )
        
        if filters.min_properties_purchased:
            query = query.filter(Lead.properties_purchased >= filters.min_properties_purchased)
        
        # Date filters
        if filters.created_after:
            query = query.filter(Lead.created_at >= filters.created_after)
        if filters.created_before:
            query = query.filter(Lead.created_at <= filters.created_before)
        
        # Search
        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.outerjoin(Property).outerjoin(Owner).filter(
                or_(
                    Lead.contact_name.ilike(search_term),
                    Property.address.ilike(search_term),
                    Owner.name.ilike(search_term)
                )
            )
        
        return query
    
    def _apply_sorting(self, query, sort_by: str = None, sort_order: str = "desc"):
        """Apply sorting to query"""
        sort_columns = {
            "created_at": Lead.created_at,
            "updated_at": Lead.updated_at,
            "last_contact": Lead.last_contact_date,
            "next_follow_up": Lead.next_follow_up_date,
            "status": Lead.status,
            "total_attempts": Lead.total_attempts,
        }
        
        column = sort_columns.get(sort_by, Lead.created_at)
        
        if sort_order == "asc":
            return query.order_by(column.asc())
        return query.order_by(column.desc())
    
    def create(self, data: LeadCreate) -> Lead:
        """Create a new lead"""
        lead_dict = data.model_dump()
        
        # Handle skip trace data
        if data.skip_trace_data:
            lead_dict["skip_trace_data"] = data.skip_trace_data.model_dump()
            lead_dict["skip_trace_status"] = "complete"
            lead_dict["skip_trace_date"] = datetime.utcnow()
        
        # Handle buyer criteria
        if data.buyer_criteria:
            lead_dict["buyer_criteria"] = data.buyer_criteria.model_dump()
        
        lead = Lead(**lead_dict)
        
        # Set contact name from owner if not provided
        if not lead.contact_name and lead.property_id:
            property = self.db.query(Property).filter(Property.id == lead.property_id).first()
            if property and property.owner:
                lead.contact_name = property.owner.name
                lead.owner_id = property.owner.id
        
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        
        return lead
    
    def create_bulk(self, data: BulkLeadCreate) -> List[Lead]:
        """Create leads from multiple properties"""
        leads = []
        
        for property_id in data.property_ids:
            # Check if lead already exists for this property
            existing = (
                self.db.query(Lead)
                .filter(
                    Lead.property_id == property_id,
                    Lead.lead_type == data.lead_type,
                    Lead.is_deleted == False
                )
                .first()
            )
            
            if existing:
                continue
            
            lead_data = LeadCreate(
                property_id=property_id,
                lead_type=data.lead_type,
                source=data.source,
                assigned_to=data.assigned_to,
                tags=data.tags
            )
            
            lead = self.create(lead_data)
            leads.append(lead)
        
        return leads
    
    def update(self, lead_id: int, data: LeadUpdate) -> Optional[Lead]:
        """Update a lead"""
        lead = self.get(lead_id)
        if not lead:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Handle skip trace data
        if "skip_trace_data" in update_data and update_data["skip_trace_data"]:
            update_data["skip_trace_data"] = update_data["skip_trace_data"].model_dump() if hasattr(update_data["skip_trace_data"], "model_dump") else update_data["skip_trace_data"]
            update_data["skip_trace_status"] = "complete"
            update_data["skip_trace_date"] = datetime.utcnow()
        
        # Handle buyer criteria
        if "buyer_criteria" in update_data and update_data["buyer_criteria"]:
            update_data["buyer_criteria"] = update_data["buyer_criteria"].model_dump() if hasattr(update_data["buyer_criteria"], "model_dump") else update_data["buyer_criteria"]
        
        for field, value in update_data.items():
            setattr(lead, field, value)
        
        lead.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(lead)
        
        return lead
    
    def delete(self, lead_id: int) -> bool:
        """Soft delete a lead"""
        lead = self.get(lead_id)
        if not lead:
            return False
        
        lead.is_deleted = True
        self.db.commit()
        return True
    
    def log_outreach(self, lead_id: int, data: OutreachCreate) -> OutreachAttempt:
        """Log an outreach attempt"""
        lead = self.get(lead_id)
        if not lead:
            raise ValueError("Lead not found")
        
        attempt = OutreachAttempt(
            lead_id=lead_id,
            **data.model_dump()
        )
        attempt.timestamp = datetime.utcnow()
        
        self.db.add(attempt)
        
        # Update lead stats
        lead.total_attempts += 1
        lead.last_contact_date = datetime.utcnow()
        
        # Update status based on outcome
        if data.outcome in [OutreachOutcome.SPOKE_APPOINTMENT]:
            lead.status = LeadStatus.APPOINTMENT_SET
        elif data.outcome in [OutreachOutcome.SPOKE_FOLLOW_UP]:
            lead.status = LeadStatus.CONTACTED
        elif data.outcome in [OutreachOutcome.WRONG_NUMBER, OutreachOutcome.DISCONNECTED]:
            pass  # Keep current status
        elif data.outcome == OutreachOutcome.SPOKE_NOT_INTERESTED:
            lead.status = LeadStatus.DEAD
        elif data.outcome == OutreachOutcome.STOP_REQUEST:
            lead.status = LeadStatus.DO_NOT_CONTACT
        elif lead.status == LeadStatus.NEW:
            lead.status = LeadStatus.ATTEMPTING_CONTACT
        
        # Set follow-up
        if data.follow_up_date:
            lead.next_follow_up_date = data.follow_up_date.date()
        
        self.db.commit()
        self.db.refresh(attempt)
        
        return attempt
    
    def get_pipeline_counts(self, lead_type: LeadType = LeadType.SELLER) -> dict:
        """Get counts for each pipeline stage"""
        counts = (
            self.db.query(Lead.status, func.count(Lead.id))
            .filter(Lead.lead_type == lead_type, Lead.is_deleted == False)
            .group_by(Lead.status)
            .all()
        )
        
        return {status.value: count for status, count in counts}
    
    def get_follow_ups_due(self, days_ahead: int = 7) -> List[Lead]:
        """Get leads with follow-ups due"""
        end_date = date.today() + timedelta(days=days_ahead)
        
        return (
            self.db.query(Lead)
            .filter(
                Lead.next_follow_up_date <= end_date,
                Lead.status.notin_([LeadStatus.DEAD, LeadStatus.DO_NOT_CONTACT, LeadStatus.CLOSED]),
                Lead.is_deleted == False
            )
            .order_by(Lead.next_follow_up_date.asc())
            .all()
        )

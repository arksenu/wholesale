from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import Dict, Any, List
from datetime import datetime, date, timedelta
from collections import defaultdict

from app.models import Property, Owner, Lead, Deal, OutreachAttempt, Transaction
from app.models.lead import LeadType, LeadStatus
from app.models.deal import DealStatus
from app.models.outreach import OutreachChannel, OutreachOutcome


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_dashboard_metrics(self) -> Dict[str, Any]:
        """Get comprehensive dashboard metrics"""
        return {
            "properties": self._get_property_metrics(),
            "seller_leads": self._get_seller_lead_metrics(),
            "buyer_leads": self._get_buyer_lead_metrics(),
            "deals": self._get_deal_metrics(),
            "outreach": self._get_outreach_metrics(),
        }
    
    def _get_property_metrics(self) -> Dict[str, Any]:
        """Get property-related metrics"""
        total = self.db.query(Property).filter(Property.is_deleted == False).count()
        
        absentee_count = (
            self.db.query(Property)
            .join(Owner)
            .filter(Property.is_deleted == False, Owner.is_absentee == True)
            .count()
        )
        
        high_equity_count = (
            self.db.query(Property)
            .filter(
                Property.is_deleted == False,
                Property.equity_percentage >= 40
            )
            .count()
        )
        
        free_clear_count = (
            self.db.query(Property)
            .filter(Property.is_deleted == False, Property.is_free_and_clear == True)
            .count()
        )
        
        tax_delinquent_count = (
            self.db.query(Property)
            .filter(Property.is_deleted == False, Property.is_tax_delinquent == True)
            .count()
        )
        
        # Value distribution
        value_ranges = self._get_value_distribution()
        
        return {
            "total": total,
            "absentee": absentee_count,
            "high_equity": high_equity_count,
            "free_and_clear": free_clear_count,
            "tax_delinquent": tax_delinquent_count,
            "value_distribution": value_ranges,
        }
    
    def _get_value_distribution(self) -> List[Dict[str, Any]]:
        """Get property value distribution by ranges"""
        ranges = [
            (0, 5000000, "$0-$50k"),
            (5000000, 10000000, "$50k-$100k"),
            (10000000, 15000000, "$100k-$150k"),
            (15000000, 20000000, "$150k-$200k"),
            (20000000, 30000000, "$200k-$300k"),
            (30000000, None, "$300k+"),
        ]
        
        result = []
        for min_val, max_val, label in ranges:
            query = self.db.query(func.count(Property.id)).filter(
                Property.is_deleted == False,
                Property.estimated_market_value >= min_val
            )
            if max_val:
                query = query.filter(Property.estimated_market_value < max_val)
            
            count = query.scalar() or 0
            result.append({"range": label, "count": count})
        
        return result
    
    def _get_seller_lead_metrics(self) -> Dict[str, Any]:
        """Get seller lead metrics"""
        base_query = self.db.query(Lead).filter(
            Lead.is_deleted == False,
            Lead.lead_type == LeadType.SELLER
        )
        
        total = base_query.count()
        
        # Counts by status
        status_counts = (
            self.db.query(Lead.status, func.count(Lead.id))
            .filter(Lead.is_deleted == False, Lead.lead_type == LeadType.SELLER)
            .group_by(Lead.status)
            .all()
        )
        
        by_status = {status.value: count for status, count in status_counts}
        
        # With contact info
        with_phone = base_query.filter(
            Lead.skip_trace_data.op('->>')('phones') != '[]',
            Lead.skip_trace_data.op('->>')('phones') != None
        ).count()
        
        # Calculate rates
        contacted = sum(by_status.get(s, 0) for s in [
            "contacted", "appointment_set", "offer_made", "under_contract", "closed"
        ])
        appointments = sum(by_status.get(s, 0) for s in [
            "appointment_set", "offer_made", "under_contract", "closed"
        ])
        contracts = by_status.get("under_contract", 0) + by_status.get("closed", 0)
        
        contact_rate = (contacted / total * 100) if total > 0 else 0
        appointment_rate = (appointments / contacted * 100) if contacted > 0 else 0
        contract_rate = (contracts / appointments * 100) if appointments > 0 else 0
        
        # Leads by source
        source_counts = (
            self.db.query(Lead.source, func.count(Lead.id))
            .filter(Lead.is_deleted == False, Lead.lead_type == LeadType.SELLER)
            .group_by(Lead.source)
            .all()
        )
        
        by_source = {source or "Unknown": count for source, count in source_counts}
        
        # Follow-ups due
        follow_ups_due = (
            self.db.query(Lead)
            .filter(
                Lead.is_deleted == False,
                Lead.lead_type == LeadType.SELLER,
                Lead.next_follow_up_date <= date.today(),
                Lead.status.notin_([LeadStatus.DEAD, LeadStatus.DO_NOT_CONTACT, LeadStatus.CLOSED])
            )
            .count()
        )
        
        return {
            "total": total,
            "by_status": by_status,
            "with_phone": with_phone,
            "contact_rate": round(contact_rate, 1),
            "appointment_rate": round(appointment_rate, 1),
            "contract_rate": round(contract_rate, 1),
            "by_source": by_source,
            "follow_ups_due": follow_ups_due,
        }
    
    def _get_buyer_lead_metrics(self) -> Dict[str, Any]:
        """Get buyer lead metrics"""
        base_query = self.db.query(Lead).filter(
            Lead.is_deleted == False,
            Lead.lead_type == LeadType.BUYER
        )
        
        total = base_query.count()
        verified = base_query.filter(Lead.status == LeadStatus.VERIFIED).count()
        
        # By price range
        # This would require parsing buyer_criteria JSON
        
        return {
            "total": total,
            "verified": verified,
            "active": base_query.filter(Lead.status != LeadStatus.INACTIVE).count(),
        }
    
    def _get_deal_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get deal metrics"""
        base_query = self.db.query(Deal).filter(Deal.is_deleted == False)
        
        # Active deals by stage
        stage_counts = (
            self.db.query(Deal.status, func.count(Deal.id))
            .filter(Deal.is_deleted == False)
            .group_by(Deal.status)
            .all()
        )
        
        by_status = {status.value: count for status, count in stage_counts}
        
        # Closed deals in period
        period_start = date.today() - timedelta(days=days)
        closed_query = base_query.filter(
            Deal.status == DealStatus.CLOSED,
            Deal.actual_close_date >= period_start
        )
        
        closed_deals = closed_query.all()
        total_fees = sum(d.assignment_fee or 0 for d in closed_deals)
        avg_fee = total_fees / len(closed_deals) if closed_deals else 0
        
        # Monthly trend
        monthly_data = self._get_monthly_deal_data()
        
        return {
            "by_status": by_status,
            "closed_this_month": len(closed_deals),
            "total_fees_this_month": total_fees,
            "average_fee": avg_fee,
            "monthly_trend": monthly_data,
        }
    
    def _get_monthly_deal_data(self, months: int = 6) -> List[Dict[str, Any]]:
        """Get monthly deal data for trending"""
        result = []
        today = date.today()
        
        for i in range(months - 1, -1, -1):
            month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
            if month_start.month == 12:
                month_end = month_start.replace(year=month_start.year + 1, month=1, day=1)
            else:
                month_end = month_start.replace(month=month_start.month + 1, day=1)
            
            closed = (
                self.db.query(Deal)
                .filter(
                    Deal.is_deleted == False,
                    Deal.status == DealStatus.CLOSED,
                    Deal.actual_close_date >= month_start,
                    Deal.actual_close_date < month_end
                )
                .all()
            )
            
            result.append({
                "month": month_start.strftime("%b %Y"),
                "count": len(closed),
                "total_fees": sum(d.assignment_fee or 0 for d in closed),
            })
        
        return result
    
    def _get_outreach_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get outreach activity metrics"""
        period_start = datetime.now() - timedelta(days=days)
        
        base_query = self.db.query(OutreachAttempt).filter(
            OutreachAttempt.timestamp >= period_start
        )
        
        total = base_query.count()
        
        # By channel
        channel_counts = (
            self.db.query(OutreachAttempt.channel, func.count(OutreachAttempt.id))
            .filter(OutreachAttempt.timestamp >= period_start)
            .group_by(OutreachAttempt.channel)
            .all()
        )
        
        by_channel = {channel.value: count for channel, count in channel_counts}
        
        # By outcome
        outcome_counts = (
            self.db.query(OutreachAttempt.outcome, func.count(OutreachAttempt.id))
            .filter(
                OutreachAttempt.timestamp >= period_start,
                OutreachAttempt.outcome != None
            )
            .group_by(OutreachAttempt.outcome)
            .all()
        )
        
        by_outcome = {outcome.value: count for outcome, count in outcome_counts if outcome}
        
        return {
            "total": total,
            "by_channel": by_channel,
            "by_outcome": by_outcome,
        }
    
    def get_geographic_heatmap(self) -> List[Dict[str, Any]]:
        """Get data for geographic heatmap"""
        data = (
            self.db.query(
                Property.zip_code,
                func.count(Property.id).label("property_count"),
                func.avg(Property.estimated_market_value).label("avg_value")
            )
            .filter(Property.is_deleted == False, Property.zip_code != None)
            .group_by(Property.zip_code)
            .all()
        )
        
        return [
            {
                "zip_code": row.zip_code,
                "property_count": row.property_count,
                "avg_value": int(row.avg_value) if row.avg_value else 0
            }
            for row in data
        ]

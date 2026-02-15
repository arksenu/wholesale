from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from app.models.outreach import OutreachChannel, OutreachDirection, OutreachOutcome


class OutreachCreate(BaseModel):
    channel: OutreachChannel
    direction: OutreachDirection = OutreachDirection.OUTBOUND
    outcome: Optional[OutreachOutcome] = None
    
    phone_used: Optional[str] = None
    email_used: Optional[str] = None
    
    message_content: Optional[str] = None
    script_used: Optional[str] = None
    
    notes: Optional[str] = None
    duration_seconds: Optional[int] = None
    
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None


class OutreachUpdate(BaseModel):
    outcome: Optional[OutreachOutcome] = None
    notes: Optional[str] = None
    duration_seconds: Optional[int] = None
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None


class OutreachResponse(BaseModel):
    id: int
    lead_id: int
    
    channel: OutreachChannel
    direction: OutreachDirection
    outcome: Optional[OutreachOutcome] = None
    
    phone_used: Optional[str] = None
    email_used: Optional[str] = None
    
    message_content: Optional[str] = None
    script_used: Optional[str] = None
    
    notes: Optional[str] = None
    duration_seconds: Optional[int] = None
    
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None
    
    timestamp: datetime
    created_by: Optional[str] = None
    
    class Config:
        from_attributes = True


class QuickLogRequest(BaseModel):
    """Quick activity logging from lead card"""
    channel: OutreachChannel
    outcome: OutreachOutcome
    notes: Optional[str] = None
    schedule_follow_up_days: Optional[int] = None

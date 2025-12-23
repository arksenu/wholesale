from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime,
    ForeignKey, Enum as SQLEnum, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class OutreachChannel(str, enum.Enum):
    CALL = "call"
    SMS = "sms"
    EMAIL = "email"
    MAIL = "mail"
    DOOR_KNOCK = "door_knock"
    OTHER = "other"


class OutreachDirection(str, enum.Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class OutreachOutcome(str, enum.Enum):
    # Call outcomes
    NO_ANSWER = "no_answer"
    LEFT_VOICEMAIL = "left_voicemail"
    BUSY = "busy"
    WRONG_NUMBER = "wrong_number"
    DISCONNECTED = "disconnected"
    
    # Conversation outcomes
    SPOKE_NOT_INTERESTED = "spoke_not_interested"
    SPOKE_FOLLOW_UP = "spoke_follow_up"
    SPOKE_APPOINTMENT = "spoke_appointment"
    SPOKE_OFFER_MADE = "spoke_offer_made"
    
    # SMS outcomes
    SENT = "sent"
    DELIVERED = "delivered"
    REPLIED = "replied"
    STOP_REQUEST = "stop_request"
    
    # Email outcomes
    OPENED = "opened"
    CLICKED = "clicked"
    BOUNCED = "bounced"
    UNSUBSCRIBED = "unsubscribed"
    
    # Mail outcomes
    MAILED = "mailed"
    RETURNED = "returned"
    
    # Door knock outcomes
    NOT_HOME = "not_home"
    SPOKE_AT_DOOR = "spoke_at_door"
    
    # Generic
    OTHER = "other"


class OutreachAttempt(Base):
    __tablename__ = "outreach_attempts"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Lead reference
    lead_id = Column(BigInteger, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Outreach details
    channel = Column(SQLEnum(OutreachChannel), nullable=False, index=True)
    direction = Column(SQLEnum(OutreachDirection), default=OutreachDirection.OUTBOUND)
    outcome = Column(SQLEnum(OutreachOutcome), index=True)
    
    # Contact info used
    phone_used = Column(String(20))
    email_used = Column(String(255))
    
    # Content
    message_content = Column(Text)  # For SMS/email
    script_used = Column(String(100))  # Which call script was used
    
    # Notes
    notes = Column(Text)
    
    # Duration (for calls)
    duration_seconds = Column(Integer)
    
    # Follow-up
    follow_up_date = Column(DateTime)
    follow_up_notes = Column(Text)
    
    # Metadata
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    created_by = Column(String(100))
    
    # Additional data
    additional_data = Column(JSONB, default=dict)
    
    # Relationships
    lead = relationship("Lead", back_populates="outreach_attempts")
    
    __table_args__ = (
        Index('idx_outreach_lead_date', 'lead_id', 'timestamp'),
        Index('idx_outreach_channel_outcome', 'channel', 'outcome'),
    )
    
    def __repr__(self):
        return f"<OutreachAttempt {self.id}: {self.channel.value} - {self.outcome.value if self.outcome else 'pending'}>"

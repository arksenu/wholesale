from sqlalchemy import (
    Column, BigInteger, String, DateTime, Index
)
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # Action info
    action = Column(String(100), nullable=False, index=True)  # e.g., "lead.status_change", "property.import"
    
    # Entity info
    entity_type = Column(String(50), index=True)  # e.g., "lead", "property", "deal"
    entity_id = Column(BigInteger, index=True)
    
    # User info
    user_id = Column(String(100), index=True)
    user_name = Column(String(255))
    
    # Change details
    old_values = Column(JSONB, default=dict)
    new_values = Column(JSONB, default=dict)
    
    # Additional context
    extra_data = Column(JSONB, default=dict)
    
    # Timestamp
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_audit_entity', 'entity_type', 'entity_id'),
        Index('idx_audit_user_time', 'user_id', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<AuditLog {self.id}: {self.action}>"

from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean, DateTime,
    Enum as SQLEnum, Index
)
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
import enum

from app.core.database import Base


class ListType(str, enum.Enum):
    SELLER = "seller"
    BUYER = "buyer"
    PROPERTY = "property"


class SavedList(Base):
    __tablename__ = "saved_lists"
    
    id = Column(BigInteger, primary_key=True, index=True)
    
    # List info
    name = Column(String(255), nullable=False)
    description = Column(Text)
    list_type = Column(SQLEnum(ListType), default=ListType.PROPERTY, index=True)
    
    # Filter criteria (saved filter configuration)
    filters = Column(JSONB, default=dict)
    # Structure matches the filter API format
    
    # Cached count
    cached_count = Column(Integer, default=0)
    last_count_update = Column(DateTime)
    
    # Static list (specific IDs vs dynamic filter)
    is_static = Column(Boolean, default=False)
    static_ids = Column(JSONB, default=list)  # List of property/lead IDs
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100))
    is_deleted = Column(Boolean, default=False, index=True)
    
    __table_args__ = (
        Index('idx_list_type', 'list_type'),
    )
    
    def __repr__(self):
        return f"<SavedList {self.id}: {self.name}>"

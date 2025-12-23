from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.models.saved_list import ListType


class SavedListCreate(BaseModel):
    name: str
    description: Optional[str] = None
    list_type: ListType = ListType.PROPERTY
    filters: Dict[str, Any] = {}
    is_static: bool = False
    static_ids: List[int] = []


class SavedListUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    static_ids: Optional[List[int]] = None


class SavedListResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    list_type: ListType
    filters: Dict[str, Any] = {}
    is_static: bool = False
    cached_count: int = 0
    last_count_update: Optional[datetime] = None
    
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    
    class Config:
        from_attributes = True


class SavedListWithItems(SavedListResponse):
    """List with actual items included"""
    items: List[Any] = []
    total: int = 0
    page: int = 1
    page_size: int = 50
    total_pages: int = 1

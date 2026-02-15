from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import math

from app.core.database import get_db
from app.models import SavedList, Property, Lead
from app.models.saved_list import ListType
from app.schemas.saved_list import (
    SavedListCreate, SavedListUpdate, SavedListResponse, SavedListWithItems
)
from app.services.property_service import PropertyService
from app.services.lead_service import LeadService
from app.schemas.property import PropertyFilters
from app.schemas.lead import LeadFilters

router = APIRouter()


@router.get("", response_model=List[SavedListResponse])
def list_saved_lists(
    list_type: Optional[ListType] = None,
    db: Session = Depends(get_db)
):
    """Get all saved lists"""
    query = db.query(SavedList).filter(SavedList.is_deleted == False)
    
    if list_type:
        query = query.filter(SavedList.list_type == list_type)
    
    return query.order_by(SavedList.created_at.desc()).all()


@router.get("/{list_id}", response_model=SavedListResponse)
def get_saved_list(list_id: int, db: Session = Depends(get_db)):
    """Get a saved list by ID"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    return saved_list


@router.get("/{list_id}/items")
def get_list_items(
    list_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get items in a saved list"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    if saved_list.is_static:
        # Return specific IDs
        if saved_list.list_type == ListType.PROPERTY:
            items = db.query(Property).filter(
                Property.id.in_(saved_list.static_ids),
                Property.is_deleted == False
            ).offset((page - 1) * page_size).limit(page_size).all()
            total = len(saved_list.static_ids)
        else:
            items = db.query(Lead).filter(
                Lead.id.in_(saved_list.static_ids),
                Lead.is_deleted == False
            ).offset((page - 1) * page_size).limit(page_size).all()
            total = len(saved_list.static_ids)
    else:
        # Apply dynamic filters
        if saved_list.list_type == ListType.PROPERTY:
            service = PropertyService(db)
            filters = PropertyFilters(**saved_list.filters)
            items, total = service.list(filters, page, page_size)
        else:
            service = LeadService(db)
            filters = LeadFilters(**saved_list.filters)
            items, total = service.list(filters, page, page_size)
    
    return {
        "list": saved_list,
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(total / page_size) if total > 0 else 1
    }


@router.post("", response_model=SavedListResponse)
def create_saved_list(data: SavedListCreate, db: Session = Depends(get_db)):
    """Create a new saved list"""
    saved_list = SavedList(**data.model_dump())
    
    db.add(saved_list)
    db.commit()
    db.refresh(saved_list)
    
    # Update cached count
    _update_list_count(db, saved_list)
    
    return saved_list


@router.patch("/{list_id}", response_model=SavedListResponse)
def update_saved_list(
    list_id: int,
    data: SavedListUpdate,
    db: Session = Depends(get_db)
):
    """Update a saved list"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(saved_list, field, value)
    
    db.commit()
    db.refresh(saved_list)
    
    # Update cached count
    _update_list_count(db, saved_list)
    
    return saved_list


@router.delete("/{list_id}")
def delete_saved_list(list_id: int, db: Session = Depends(get_db)):
    """Delete a saved list"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    saved_list.is_deleted = True
    db.commit()
    
    return {"status": "deleted"}


@router.post("/{list_id}/add-items")
def add_items_to_list(
    list_id: int,
    item_ids: List[int],
    db: Session = Depends(get_db)
):
    """Add items to a static list"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    if not saved_list.is_static:
        raise HTTPException(status_code=400, detail="Cannot add items to dynamic list")
    
    current_ids = set(saved_list.static_ids or [])
    current_ids.update(item_ids)
    saved_list.static_ids = list(current_ids)
    
    db.commit()
    
    # Update cached count
    _update_list_count(db, saved_list)
    
    return {"status": "added", "count": len(item_ids)}


@router.post("/{list_id}/remove-items")
def remove_items_from_list(
    list_id: int,
    item_ids: List[int],
    db: Session = Depends(get_db)
):
    """Remove items from a static list"""
    saved_list = db.query(SavedList).filter(
        SavedList.id == list_id,
        SavedList.is_deleted == False
    ).first()
    
    if not saved_list:
        raise HTTPException(status_code=404, detail="List not found")
    
    if not saved_list.is_static:
        raise HTTPException(status_code=400, detail="Cannot remove items from dynamic list")
    
    current_ids = set(saved_list.static_ids or [])
    current_ids.difference_update(item_ids)
    saved_list.static_ids = list(current_ids)
    
    db.commit()
    
    # Update cached count
    _update_list_count(db, saved_list)
    
    return {"status": "removed", "count": len(item_ids)}


def _update_list_count(db: Session, saved_list: SavedList):
    """Update the cached count for a list"""
    from datetime import datetime
    
    if saved_list.is_static:
        saved_list.cached_count = len(saved_list.static_ids or [])
    else:
        if saved_list.list_type == ListType.PROPERTY:
            service = PropertyService(db)
            filters = PropertyFilters(**saved_list.filters)
            _, total = service.list(filters, page=1, page_size=1)
        else:
            service = LeadService(db)
            filters = LeadFilters(**saved_list.filters)
            _, total = service.list(filters, page=1, page_size=1)
        saved_list.cached_count = total
    
    saved_list.last_count_update = datetime.utcnow()
    db.commit()

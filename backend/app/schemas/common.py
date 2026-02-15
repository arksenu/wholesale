from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=500)
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


class SortParams(BaseModel):
    sort_by: Optional[str] = None
    sort_order: SortOrder = SortOrder.DESC


class BulkActionRequest(BaseModel):
    ids: List[int]
    action: str
    params: Optional[Dict[str, Any]] = None


class ImportMapping(BaseModel):
    """Column mapping for CSV/Excel import"""
    source_column: str
    target_field: str
    transform: Optional[str] = None  # e.g., "to_cents", "parse_date"


class ImportConfig(BaseModel):
    """Configuration for data import"""
    file_type: str = "csv"  # csv, xlsx
    mappings: List[ImportMapping]
    skip_rows: int = 0
    has_header: bool = True
    date_format: Optional[str] = None
    county: str = "Marion"
    state: str = "IN"


class ImportResult(BaseModel):
    """Result of import operation"""
    total_rows: int
    imported: int
    updated: int
    skipped: int
    errors: List[Dict[str, Any]]
    job_id: Optional[str] = None


class GeoPoint(BaseModel):
    latitude: float
    longitude: float


class GeoPolygon(BaseModel):
    """Polygon for geographic filtering"""
    coordinates: List[List[float]]  # [[lng, lat], [lng, lat], ...]


class ExportRequest(BaseModel):
    """Request for data export"""
    format: str = "csv"  # csv, xlsx
    columns: Optional[List[str]] = None
    filters: Optional[Dict[str, Any]] = None

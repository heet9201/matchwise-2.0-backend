"""
Common Schemas - Shared across modules
"""

from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime


class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Generic error response"""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: datetime = datetime.now()


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    page_size: int = 10
    
    class Config:
        from_attributes = True


class FilterParams(BaseModel):
    """Filter parameters"""
    filter_by: Optional[str] = None
    filter_value: Optional[str] = None
    sort_by: Optional[str] = None
    sort_order: str = "desc"


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    database: str
    redis: str
    version: str

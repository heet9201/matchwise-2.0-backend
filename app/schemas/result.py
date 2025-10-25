"""
Result Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class SwipeActionEnum(str, Enum):
    """Swipe action types"""
    PASS = "pass"
    SHORTLIST = "shortlist"
    SUPER_LIKE = "super_like"


class ShortlistItem(BaseModel):
    """Shortlisted item"""
    id: str
    comparison_id: str
    item_index: int
    overall_score: float
    match_quality: str
    ai_recommendation: str
    swipe_action: SwipeActionEnum
    created_at: datetime


class ShortlistResponse(BaseModel):
    """Response with shortlist"""
    items: List[ShortlistItem]
    total: int
    filter_by: Optional[str] = None


class HistoryItem(BaseModel):
    """History item"""
    id: str
    comparison_id: str
    session_id: str
    domain_type: str
    items_compared: int
    top_score: Optional[float]
    status: str
    created_at: datetime
    completed_at: Optional[datetime]


class HistoryResponse(BaseModel):
    """Response with history"""
    items: List[HistoryItem]
    total: int
    page: int
    page_size: int


class ResultDetailRequest(BaseModel):
    """Request for result details"""
    result_id: str


class ResultDetailResponse(BaseModel):
    """Detailed result"""
    id: str
    comparison_id: str
    item_index: int
    overall_score: float
    match_quality: str
    matching_factors: List[Dict]
    non_matching_factors: List[Dict]
    ai_recommendation: str
    confidence: float
    swipe_action: Optional[SwipeActionEnum]
    created_at: datetime


class ExportFormat(str, Enum):
    """Export format options"""
    PDF = "pdf"
    JSON = "json"
    CSV = "csv"


class ResultExportRequest(BaseModel):
    """Request to export results"""
    result_id: str
    format: ExportFormat = ExportFormat.PDF
    include_details: bool = True


class ResultExportResponse(BaseModel):
    """Response with export info"""
    result_id: str
    format: ExportFormat
    download_url: str
    expires_at: datetime

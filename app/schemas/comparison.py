"""
Comparison Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class ComparisonStatus(str, Enum):
    """Comparison status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ComparisonCreateRequest(BaseModel):
    """Request to create a new comparison"""
    user_document_id: str
    domain_type: str
    comparison_type: str = Field(..., description="What to compare against")
    custom_weights: Optional[Dict[str, float]] = None


class ComparisonCreateResponse(BaseModel):
    """Response after creating comparison"""
    comparison_id: str
    session_id: str
    domain_type: str
    status: ComparisonStatus
    created_at: datetime


class ComparisonAddItemsRequest(BaseModel):
    """Request to add items to compare"""
    comparison_id: str
    items: List[Dict] = Field(..., description="Items to compare (can be document IDs or data)")


class ComparisonAddItemsResponse(BaseModel):
    """Response after adding items"""
    comparison_id: str
    items_added: int
    total_items: int
    status: str


class ComparisonAnalyzeRequest(BaseModel):
    """Request to start analysis"""
    comparison_id: str
    
    
class ComparisonAnalyzeResponse(BaseModel):
    """Response after starting analysis"""
    comparison_id: str
    status: ComparisonStatus
    items_to_analyze: int
    estimated_time_seconds: int


class MatchingFactor(BaseModel):
    """A matching factor"""
    factor: str
    score: float
    explanation: str
    importance: str


class NonMatchingFactor(BaseModel):
    """A non-matching factor"""
    factor: str
    gap: str
    severity: str
    user_value: str
    option_value: str
    recommendation: str


class ComparisonResultItem(BaseModel):
    """Single comparison result"""
    item_id: str
    item_index: int
    overall_score: float
    match_quality: str
    matching_factors: List[MatchingFactor]
    non_matching_factors: List[NonMatchingFactor]
    ai_recommendation: str
    confidence: float


class ComparisonStatusResponse(BaseModel):
    """Response for status check"""
    comparison_id: str
    status: ComparisonStatus
    progress: float
    items_analyzed: int
    total_items: int
    current_item: Optional[str] = None


class ComparisonResultsResponse(BaseModel):
    """Response with comparison results"""
    comparison_id: str
    session_id: str
    domain_type: str
    status: ComparisonStatus
    results: List[ComparisonResultItem]
    total_results: int
    completed_at: Optional[datetime]


class SwipeAction(str, Enum):
    """Swipe action enum"""
    PASS = "pass"
    SHORTLIST = "shortlist"
    SUPER_LIKE = "super_like"


class ComparisonSwipeRequest(BaseModel):
    """Request to record swipe action"""
    comparison_id: str
    item_id: str
    action: SwipeAction
    

class ComparisonSwipeResponse(BaseModel):
    """Response after swipe"""
    comparison_id: str
    item_id: str
    action: SwipeAction
    recorded_at: datetime

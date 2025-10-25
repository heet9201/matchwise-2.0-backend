"""
Detection Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class DetectionAnalyzeRequest(BaseModel):
    """Request to analyze a document"""
    document_id: str


class DetectionResult(BaseModel):
    """Detection result"""
    type: str
    confidence: float
    confidence_level: str
    extracted_fields: Dict
    reasoning: str
    suggestions: List[str]


class ComparisonSuggestion(BaseModel):
    """Comparison suggestion"""
    type: str
    description: str
    icon: str
    confidence: float


class DetectionAnalyzeResponse(BaseModel):
    """Response from detection analysis"""
    document_id: str
    detection: DetectionResult
    primary_suggestion: ComparisonSuggestion
    alternative_suggestions: List[ComparisonSuggestion]
    allow_custom: bool


class DetectionSuggestRequest(BaseModel):
    """Request for comparison suggestions"""
    document_id: str
    detected_type: Optional[str] = None


class DetectionSuggestResponse(BaseModel):
    """Response with comparison suggestions"""
    document_id: str
    primary: ComparisonSuggestion
    alternatives: List[ComparisonSuggestion]
    reasoning: str
    allow_custom: bool


class DetectionCorrectRequest(BaseModel):
    """Request to correct detection"""
    document_id: str
    corrected_type: str
    corrected_fields: Optional[Dict] = None


class DetectionCorrectResponse(BaseModel):
    """Response after correction"""
    document_id: str
    updated_type: str
    updated_fields: Dict
    status: str


class SupportedTypesResponse(BaseModel):
    """List of supported document types"""
    types: List[Dict[str, str]]
    total: int

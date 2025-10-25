"""
Upload Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class DocumentUploadResponse(BaseModel):
    """Response after uploading a document"""
    document_id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class TextUploadRequest(BaseModel):
    """Request for uploading text content directly"""
    text: str = Field(..., min_length=10, max_length=50000)
    title: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class TextUploadResponse(BaseModel):
    """Response after uploading text"""
    document_id: str
    char_count: int
    word_count: int
    status: str
    created_at: datetime


class DocumentInfoResponse(BaseModel):
    """Detailed document information"""
    id: str
    filename: str
    file_type: str
    file_size: int
    detected_type: Optional[str]
    detection_confidence: Optional[float]
    extracted_fields: Optional[dict]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """List of documents"""
    documents: list[DocumentInfoResponse]
    total: int
    page: int
    page_size: int

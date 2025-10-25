"""
Document Model
"""

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Index, CheckConstraint, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database.connection import Base


class Document(Base):
    """Document model for uploaded files"""
    
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=True)  # Original uploaded name
    file_path = Column(String(500), nullable=False)  # S3 URL or local path
    file_type = Column(String(50), nullable=False)  # PDF, DOCX, JPG, PNG, TXT, CSV
    file_size = Column(Integer, nullable=False)  # In bytes
    title = Column(String(255), nullable=True)  # User-provided title
    description = Column(Text, nullable=True)  # User-provided description
    content = Column(Text, nullable=True)  # Extracted text content
    status = Column(String(50), default='uploaded', nullable=False)  # uploaded, analyzed, corrected
    detected_type = Column(String(50), nullable=True)  # resume, job, biodata, product, etc.
    detection_confidence = Column(Float, nullable=True)  # 0-1
    extracted_fields = Column(JSONB, nullable=True)  # Domain-specific fields
    is_deleted = Column(Boolean, default=False, nullable=False)  # Soft delete
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="documents")
    
    # Indexes and constraints
    __table_args__ = (
        Index('idx_document_user_id', 'user_id'),
        Index('idx_document_detected_type', 'detected_type'),
        Index('idx_document_created_at', 'created_at'),
        CheckConstraint('file_size > 0', name='check_file_size_positive'),
    )
    
    def __repr__(self):
        return f"<Document {self.filename}>"

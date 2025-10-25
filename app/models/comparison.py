"""
Comparison Model
"""

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Index, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database.connection import Base


class ComparisonStatus(str, enum.Enum):
    """Comparison status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Comparison(Base):
    """Comparison session model"""
    
    __tablename__ = "comparisons"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    domain_type = Column(String(50), nullable=False)  # job, marriage, product, etc.
    comparison_type = Column(String(50), nullable=True)  # Type of comparison
    user_document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    comparison_items = Column(JSONB, nullable=False, default=[])  # Array of items to compare
    status = Column(SQLEnum(ComparisonStatus), default=ComparisonStatus.PENDING, nullable=False)
    progress_percentage = Column(Integer, default=0, nullable=False)
    current_step = Column(String(100), nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)  # Soft delete
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="comparisons")
    user_document = relationship("Document", foreign_keys=[user_document_id])
    results = relationship("Result", back_populates="comparison", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_comparison_user_id', 'user_id'),
        Index('idx_comparison_session_id', 'session_id'),
        Index('idx_comparison_status', 'status'),
        Index('idx_comparison_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Comparison {self.session_id}>"

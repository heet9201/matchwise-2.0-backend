"""
Result Model
"""

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Index, CheckConstraint, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database.connection import Base


class SwipeAction(str, enum.Enum):
    """Swipe action enumeration"""
    LEFT = "left"  # Reject
    RIGHT = "right"  # Accept/Shortlist
    UP = "up"  # Super like
    NONE = None  # Not swiped yet


class Result(Base):
    """Comparison result model"""
    
    __tablename__ = "results"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    comparison_id = Column(UUID(as_uuid=True), ForeignKey("comparisons.id", ondelete="CASCADE"), nullable=False)
    item_index = Column(Integer, nullable=False)  # Index in comparison_items array
    item_data = Column(JSONB, nullable=True)  # Copy of the item data
    overall_score = Column(Float, nullable=False)  # 0-100
    matching_factors = Column(JSONB, nullable=False, default=[])  # Array of matching factors
    non_matching_factors = Column(JSONB, nullable=False, default=[])  # Array of non-matching factors
    ai_recommendation = Column(String, nullable=True)  # AI-generated recommendation
    confidence = Column(Float, nullable=True)  # 0-1
    swipe_action = Column(String(20), nullable=True)  # left, right, up, or None
    is_deleted = Column(Boolean, default=False, nullable=False)  # Soft delete
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    comparison = relationship("Comparison", back_populates="results")
    
    # Indexes and constraints
    __table_args__ = (
        Index('idx_result_comparison_id', 'comparison_id'),
        Index('idx_result_overall_score', 'overall_score', postgresql_using='btree', postgresql_ops={'overall_score': 'DESC'}),
        Index('idx_result_swipe_action', 'swipe_action'),
        Index('idx_result_created_at', 'created_at', postgresql_using='btree', postgresql_ops={'created_at': 'DESC'}),
        CheckConstraint('overall_score >= 0 AND overall_score <= 100', name='check_score_range'),
    )
    
    def __repr__(self):
        return f"<Result {self.id} score={self.overall_score}>"

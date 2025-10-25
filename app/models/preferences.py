"""
User Preferences Model
"""

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database.connection import Base


class DetectionSensitivity(str, enum.Enum):
    """Detection sensitivity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Theme(str, enum.Enum):
    """UI theme options"""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


class UserPreferences(Base):
    """User preferences model"""
    
    __tablename__ = "user_preferences"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    auto_detection_sensitivity = Column(
        SQLEnum(DetectionSensitivity), 
        default=DetectionSensitivity.MEDIUM, 
        nullable=False
    )
    preferred_domains = Column(ARRAY(String), nullable=True, default=[])  # job, marriage, product, etc.
    theme = Column(SQLEnum(Theme), default=Theme.LIGHT, nullable=False)
    notifications_enabled = Column(Boolean, default=True, nullable=False)
    email_notifications = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="preferences")
    
    def __repr__(self):
        return f"<UserPreferences user_id={self.user_id}>"

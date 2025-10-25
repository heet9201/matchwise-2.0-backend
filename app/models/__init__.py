"""Database models"""

# Import all models here to ensure proper registration with SQLAlchemy
# Order matters for relationships!
from app.models.user import User
from app.models.document import Document
from app.models.comparison import Comparison
from app.models.result import Result
from app.models.preferences import UserPreferences

__all__ = [
    "User",
    "Document",
    "Comparison",
    "Result",
    "UserPreferences"
]

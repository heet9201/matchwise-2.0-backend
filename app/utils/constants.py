"""
Application Constants
"""

from enum import Enum


class DocumentType(str, Enum):
    """Document types"""
    RESUME = "resume"
    JOB_DESCRIPTION = "job_description"
    BIODATA = "biodata"
    PRODUCT = "product"
    REAL_ESTATE = "real_estate"
    EDUCATION = "education"
    OTHER = "other"


class FileType(str, Enum):
    """Supported file types"""
    PDF = "pdf"
    DOCX = "docx"
    DOC = "doc"
    JPG = "jpg"
    JPEG = "jpeg"
    PNG = "png"
    TXT = "txt"
    CSV = "csv"


class DomainType(str, Enum):
    """Domain types for comparison"""
    JOB = "job"
    MARRIAGE = "marriage"
    PRODUCT = "product"
    REAL_ESTATE = "real_estate"
    EDUCATION = "education"
    CUSTOM = "custom"


class ComparisonStatus(str, Enum):
    """Comparison processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SwipeAction(str, Enum):
    """Swipe actions"""
    LEFT = "left"  # Reject
    RIGHT = "right"  # Accept
    UP = "up"  # Super like


# File upload constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_MIME_TYPES = [
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
    "image/jpeg",
    "image/png",
    "text/plain",
    "text/csv",
]

# Cache TTL (seconds)
CACHE_TTL_DETECTION = 86400  # 24 hours
CACHE_TTL_COMPARISON = 3600  # 1 hour
CACHE_TTL_USER_DATA = 1800  # 30 minutes

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Error messages
ERROR_INVALID_CREDENTIALS = "Invalid email or password"
ERROR_USER_NOT_FOUND = "User not found"
ERROR_EMAIL_EXISTS = "Email already registered"
ERROR_USERNAME_EXISTS = "Username already taken"
ERROR_INVALID_TOKEN = "Invalid or expired token"
ERROR_FILE_TOO_LARGE = f"File size exceeds maximum allowed size of {MAX_FILE_SIZE} bytes"
ERROR_INVALID_FILE_TYPE = "Invalid file type. Supported types: PDF, DOCX, JPG, PNG, TXT, CSV"

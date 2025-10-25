"""
Structured JSON Logger Configuration
"""

import logging
import sys
from pythonjsonlogger import jsonlogger
from app.config import settings


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional fields"""
    
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        log_record['level'] = record.levelname
        log_record['logger'] = record.name


# Configure logger
logger = logging.getLogger("matchwise")
logger.setLevel(getattr(logging, settings.LOG_LEVEL))

# Console handler with JSON formatting
console_handler = logging.StreamHandler(sys.stdout)
formatter = CustomJsonFormatter(
    '%(timestamp)s %(level)s %(name)s %(message)s',
    rename_fields={"levelname": "level", "asctime": "timestamp"}
)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# Prevent propagation to root logger
logger.propagate = False

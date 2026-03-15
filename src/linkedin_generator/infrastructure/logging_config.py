"""
Logging configuration menggunakan structlog.

Menyediakan structured JSON logging untuk better observability
di production environment.
"""

import logging
import sys
from typing import Any, Dict

import structlog

from ..config import Settings, get_settings


def configure_logging(settings: Settings) -> None:
    """
    Configure structured logging untuk application.
    
    Args:
        settings: Application settings
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level),
    )
    
    # Configure structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    
    # Add JSON formatter untuk production
    if settings.log_format == "json" and not settings.is_development:
        processors.append(structlog.processors.JSONRenderer())
    else:
        # Pretty console output untuk development
        processors.append(structlog.dev.ConsoleRenderer())
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str, **context: Any) -> structlog.stdlib.BoundLogger:
    """
    Get structured logger dengan binding context.
    
    Args:
        name: Logger name (typically __name__)
        **context: Additional context untuk bind
        
    Returns:
        Structured logger instance
        
    Usage:
        logger = get_logger(__name__, service="linkedin-generator")
        logger.info("message", key="value")
    """
    logger = structlog.get_logger(name)
    if context:
        logger = logger.bind(**context)
    return logger


class RequestIdFilter(logging.Filter):
    """Filter untuk menambahkan request_id ke log records."""
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add request_id dari context ke log record."""
        # This will be populated by middleware
        record.request_id = getattr(record, "request_id", "-")
        return True

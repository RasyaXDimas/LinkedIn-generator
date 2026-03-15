"""API layer - FastAPI routes, middleware, dan dependencies."""

from .routes import router
from .middleware import setup_middleware
from .dependencies import get_content_service, get_settings
from .exception_handlers import setup_exception_handlers

__all__ = [
    "router",
    "setup_middleware",
    "setup_exception_handlers",
    "get_content_service",
    "get_settings",
]

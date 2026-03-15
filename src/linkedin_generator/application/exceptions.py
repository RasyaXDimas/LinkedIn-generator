"""
Application layer exceptions.

Custom exceptions untuk business logic errors.
Semua exceptions inherit dari ApplicationError untuk consistent handling.
"""

from typing import Any, Dict, Optional


class ApplicationError(Exception):
    """
    Base exception untuk application layer.
    
    Attributes:
        message: Error message
        code: Error code untuk client reference
        details: Additional error details
        status_code: HTTP status code
    """
    
    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        details: Optional[Dict[str, Any]] = None,
        status_code: int = 500
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}
        self.status_code = status_code
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception ke dictionary untuk API response."""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details
            }
        }


class ContentGenerationError(ApplicationError):
    """Exception untuk content generation failures."""
    
    def __init__(
        self,
        message: str = "Failed to generate content",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="CONTENT_GENERATION_ERROR",
            details=details,
            status_code=502
        )


class ValidationError(ApplicationError):
    """Exception untuk validation errors."""
    
    def __init__(
        self,
        message: str = "Validation failed",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details=details,
            status_code=400
        )


class RateLimitError(ApplicationError):
    """Exception untuk rate limit exceeded."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: int = 60,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            details=details,
            status_code=429
        )
        self.retry_after = retry_after


class ProviderError(ApplicationError):
    """Exception untuk AI provider errors."""
    
    def __init__(
        self,
        message: str = "AI provider error",
        provider: str = "unknown",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="PROVIDER_ERROR",
            details={"provider": provider, **(details or {})},
            status_code=502
        )
        self.provider = provider


class ConfigurationError(ApplicationError):
    """Exception untuk configuration errors."""
    
    def __init__(
        self,
        message: str = "Configuration error",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="CONFIGURATION_ERROR",
            details=details,
            status_code=500
        )


class NotFoundError(ApplicationError):
    """Exception untuk resource not found."""
    
    def __init__(
        self,
        resource: str = "Resource",
        identifier: Optional[str] = None
    ):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
        
        super().__init__(
            message=message,
            code="NOT_FOUND",
            details={"resource": resource, "identifier": identifier},
            status_code=404
        )

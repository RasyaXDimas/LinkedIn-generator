"""
FastAPI Dependencies.

Dependency injection untuk FastAPI endpoints.
Menggunakan container untuk manage service lifecycles.
"""

from typing import Generator

from fastapi import Depends, Request

from ..application.services import ContentGenerationService
from ..config import Settings, get_settings as _get_settings
from ..container import get_container
from ..infrastructure.logging_config import get_logger


logger = get_logger(__name__)


async def get_settings() -> Settings:
    """
    Get application settings.
    
    Returns:
        Settings instance
    """
    return _get_settings()


def get_content_service() -> Generator[ContentGenerationService, None, None]:
    """
    Get ContentGenerationService instance.
    
    Yields:
        ContentGenerationService instance
    """
    container = get_container()
    service = ContentGenerationService(ai_provider=container.ai_provider)
    yield service


async def get_request_id(request: Request) -> str:
    """
    Get atau generate request ID dari header.
    
    Args:
        request: FastAPI request
        
    Returns:
        Request ID string
    """
    # Check X-Request-ID header
    request_id = request.headers.get("X-Request-ID")
    
    if not request_id:
        # Generate new request ID
        import uuid
        request_id = str(uuid.uuid4())
    
    return request_id


async def get_client_ip(request: Request) -> str:
    """
    Get client IP address.
    
    Handles proxy forwarding (X-Forwarded-For).
    
    Args:
        request: FastAPI request
        
    Returns:
        Client IP address
    """
    # Check X-Forwarded-For header (proxy)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Get first IP dalam chain
        return forwarded_for.split(",")[0].strip()
    
    # Check X-Real-IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip
    
    # Fallback ke direct connection
    if request.client:
        return request.client.host
    
    return "unknown"


class RateLimiter:
    """
    Simple in-memory rate limiter.
    
    Note: Untuk production dengan multiple workers,
    gunakan Redis-based rate limiter.
    """
    
    def __init__(self):
        self._requests: dict = {}
    
    def is_allowed(self, key: str, max_requests: int, window: int) -> bool:
        """
        Check apakah request diizinkan.
        
        Args:
            key: Identifier (IP, user ID, etc)
            max_requests: Maximum requests allowed
            window: Time window dalam detik
            
        Returns:
            True jika request diizinkan
        """
        import time
        
        now = time.time()
        
        # Clean old entries
        if key in self._requests:
            self._requests[key] = [
                ts for ts in self._requests[key]
                if now - ts < window
            ]
        else:
            self._requests[key] = []
        
        # Check limit
        if len(self._requests[key]) >= max_requests:
            return False
        
        # Record request
        self._requests[key].append(now)
        return True


# Global rate limiter instance
_rate_limiter = RateLimiter()


async def rate_limit_dependency(
    request: Request,
    settings: Settings = Depends(get_settings)
) -> None:
    """
    Rate limiting dependency.
    
    Args:
        request: FastAPI request
        settings: Application settings
        
    Raises:
        HTTPException: Jika rate limit exceeded
    """
    from fastapi import HTTPException
    from starlette.status import HTTP_429_TOO_MANY_REQUESTS
    
    client_ip = await get_client_ip(request)
    
    is_allowed = _rate_limiter.is_allowed(
        key=client_ip,
        max_requests=settings.rate_limit_requests,
        window=settings.rate_limit_period
    )
    
    if not is_allowed:
        logger.warning(
            "rate_limit_exceeded",
            client_ip=client_ip,
            limit=settings.rate_limit_requests,
            window=settings.rate_limit_period
        )
        raise HTTPException(
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": f"Rate limit exceeded. Try again in {settings.rate_limit_period} seconds.",
                    "retry_after": settings.rate_limit_period
                }
            }
        )

"""
FastAPI Middleware.

Middleware untuk:
- Request ID tracking
- Logging
- CORS
- Security headers
- Request timing
"""

import time
import uuid
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from ..config import Settings
from ..infrastructure.logging_config import get_logger


logger = get_logger(__name__)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware untuk generate dan track request ID.
    
    Request ID digunakan untuk:
    - Distributed tracing
    - Request correlation dalam logs
    - Debugging
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: Callable
    ) -> Response:
        """Process request dengan request ID."""
        # Get atau generate request ID
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        
        # Store dalam request state
        request.state.request_id = request_id
        
        # Add ke logger context
        request_logger = logger.bind(request_id=request_id)
        request_logger.debug("request_started", path=request.url.path)
        
        # Process request
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Add response headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)
        
        # Log completion
        request_logger.info(
            "request_completed",
            path=request.url.path,
            method=request.method,
            status_code=response.status_code,
            process_time_ms=round(process_time * 1000, 2)
        )
        
        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware untuk request/response logging.
    
    Logs setiap request dengan:
    - Method dan path
    - Status code
    - Processing time
    - Client IP
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: Callable
    ) -> Response:
        """Log request dan response."""
        start_time = time.time()
        
        # Get client IP
        client_ip = self._get_client_ip(request)
        
        # Log request
        logger.info(
            "http_request",
            method=request.method,
            path=request.url.path,
            client_ip=client_ip,
            user_agent=request.headers.get("user-agent", "unknown")
        )
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(
                "http_request_failed",
                method=request.method,
                path=request.url.path,
                error=str(e)
            )
            raise
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            "http_response",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time_ms=round(process_time * 1000, 2)
        )
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP dari request."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        if request.client:
            return request.client.host
        
        return "unknown"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware untuk menambahkan security headers.
    
    Headers:
    - X-Content-Type-Options
    - X-Frame-Options
    - X-XSS-Protection
    - Strict-Transport-Security (HTTPS)
    - Content-Security-Policy
    """
    
    async def dispatch(
        self,
        request: Request,
        call_next: Callable
    ) -> Response:
        """Add security headers ke response."""
        response = await call_next(request)
        
        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        
        # XSS Protection
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # HTTPS enforcement (HSTS) - hanya di production
        # response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Content Security Policy
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "connect-src 'self'"
        )
        
        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Permissions Policy
        response.headers["Permissions-Policy"] = (
            "accelerometer=(), "
            "camera=(), "
            "geolocation=(), "
            "gyroscope=(), "
            "magnetometer=(), "
            "microphone=(), "
            "payment=(), "
            "usb=()"
        )
        
        return response


def setup_middleware(app: FastAPI, settings: Settings) -> None:
    """
    Setup semua middleware untuk FastAPI app.
    
    Args:
        app: FastAPI application
        settings: Application settings
    """
    # Order matters - middleware diprocess dari bawah ke atas
    
    # 1. Security Headers (innermost)
    app.add_middleware(SecurityHeadersMiddleware)
    
    # 2. Request ID
    app.add_middleware(RequestIDMiddleware)
    
    # 3. Logging
    app.add_middleware(LoggingMiddleware)
    
    # 4. Trusted Host (prevent Host header attacks)
    if settings.is_production:
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["*"]  # Configure sesuai domain Anda
        )
    
    # 5. CORS (outermost)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "*",
            "X-Request-ID",
            "X-API-Key",
            "Authorization",
            "Content-Type",
        ],
        expose_headers=["X-Request-ID", "X-Process-Time"],
        max_age=600,
    )
    
    logger.info(
        "middleware_configured",
        cors_origins=settings.cors_origins,
        environment=settings.app_environment
    )

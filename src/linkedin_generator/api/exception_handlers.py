"""
Global Exception Handlers.

Menangani semua exceptions dan mengkonversi ke standardized API responses.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
    HTTP_422_UNPROCESSABLE_ENTITY,
    HTTP_429_TOO_MANY_REQUESTS,
    HTTP_500_INTERNAL_SERVER_ERROR,
    HTTP_502_BAD_GATEWAY,
)

from ..application.exceptions import (
    ApplicationError,
    ContentGenerationError,
    NotFoundError,
    ProviderError,
    RateLimitError,
    ValidationError,
)
from ..infrastructure.logging_config import get_logger


logger = get_logger(__name__)


def setup_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers ke FastAPI app.
    
    Args:
        app: FastAPI application instance
    """
    
    @app.exception_handler(ApplicationError)
    async def handle_application_error(
        request: Request,
        exc: ApplicationError
    ) -> JSONResponse:
        """Handle custom application exceptions."""
        logger.error(
            "application_error",
            error_code=exc.code,
            message=exc.message,
            status_code=exc.status_code,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict()
        )
    
    @app.exception_handler(ValidationError)
    async def handle_validation_error(
        request: Request,
        exc: ValidationError
    ) -> JSONResponse:
        """Handle validation exceptions."""
        logger.warning(
            "validation_error",
            message=exc.message,
            details=exc.details,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_400_BAD_REQUEST,
            content=exc.to_dict()
        )
    
    @app.exception_handler(RateLimitError)
    async def handle_rate_limit_error(
        request: Request,
        exc: RateLimitError
    ) -> JSONResponse:
        """Handle rate limit exceptions."""
        logger.warning(
            "rate_limit_error",
            message=exc.message,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            content=exc.to_dict(),
            headers={"Retry-After": str(exc.retry_after)}
        )
    
    @app.exception_handler(NotFoundError)
    async def handle_not_found_error(
        request: Request,
        exc: NotFoundError
    ) -> JSONResponse:
        """Handle not found exceptions."""
        logger.warning(
            "not_found_error",
            message=exc.message,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_404_NOT_FOUND,
            content=exc.to_dict()
        )
    
    @app.exception_handler(ContentGenerationError)
    async def handle_content_generation_error(
        request: Request,
        exc: ContentGenerationError
    ) -> JSONResponse:
        """Handle content generation exceptions."""
        logger.error(
            "content_generation_error",
            message=exc.message,
            details=exc.details,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_502_BAD_GATEWAY,
            content=exc.to_dict()
        )
    
    @app.exception_handler(ProviderError)
    async def handle_provider_error(
        request: Request,
        exc: ProviderError
    ) -> JSONResponse:
        """Handle AI provider exceptions."""
        logger.error(
            "provider_error",
            provider=exc.provider,
            message=exc.message,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_502_BAD_GATEWAY,
            content=exc.to_dict()
        )
    
    @app.exception_handler(PydanticValidationError)
    async def handle_pydantic_validation_error(
        request: Request,
        exc: PydanticValidationError
    ) -> JSONResponse:
        """Handle Pydantic validation errors."""
        errors = []
        for error in exc.errors():
            errors.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            })
        
        logger.warning(
            "pydantic_validation_error",
            errors=errors,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed",
                    "details": {"errors": errors}
                }
            }
        )
    
    @app.exception_handler(Exception)
    async def handle_generic_exception(
        request: Request,
        exc: Exception
    ) -> JSONResponse:
        """Handle unhandled exceptions."""
        logger.exception(
            "unhandled_exception",
            error=str(exc),
            error_type=type(exc).__name__,
            path=request.url.path
        )
        
        return JSONResponse(
            status_code=HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                    "details": {}
                }
            }
        )
    
    logger.debug("exception_handlers_registered")

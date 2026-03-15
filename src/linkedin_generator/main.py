"""
FastAPI Application Entry Point.

Main application factory dengan proper initialization dan lifecycle management.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .api.exception_handlers import setup_exception_handlers
from .api.middleware import setup_middleware
from .api.routes import router
from .config import Settings, get_settings
from .container import get_container
from .infrastructure.logging_config import configure_logging, get_logger


logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    
    Handles startup dan shutdown events.
    """
    # Startup
    logger.info("application_startup")
    
    try:
        # Get settings
        settings = get_settings()
        
        # Configure logging
        configure_logging(settings)
        logger.info(
            "logging_configured",
            level=settings.log_level,
            format=settings.log_format
        )
        
        # Initialize container (wires dependencies)
        container = get_container()
        logger.info(
            "container_initialized",
            environment=settings.app_environment
        )
        
        # Validate configuration (warning only, don't block startup)
        from .application.services import ContentGenerationService
        service = ContentGenerationService(ai_provider=container.ai_provider)
        config_valid = await service.validate_configuration()
        
        if not config_valid:
            logger.warning(
                "configuration_validation_warning",
                message="API configuration may be invalid. Check OPENCODE_API_KEY if generation fails."
            )
            # Don't raise error - let app start, will fail on actual request if truly invalid
        else:
            logger.info("configuration_validated")
        logger.info(
            "application_startup_complete",
            version=settings.app_version,
            environment=settings.app_environment
        )
        
    except Exception as e:
        logger.exception("startup_failed", error=str(e))
        raise
    
    yield
    
    # Shutdown
    logger.info("application_shutdown")
    
    try:
        # Close AI provider connection
        container = get_container()
        await container.ai_provider.close()
        logger.info("ai_provider_closed")
        
    except Exception as e:
        logger.error("shutdown_error", error=str(e))
    
    logger.info("application_shutdown_complete")


def create_application(settings: Settings = None) -> FastAPI:
    """
    Application factory.
    
    Membuat dan mengkonfigurasi FastAPI application.
    
    Args:
        settings: Optional settings instance
        
    Returns:
        Configured FastAPI application
    """
    if settings is None:
        settings = get_settings()
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        description="AI-powered LinkedIn content generator using Kimi 2.5",
        version=settings.app_version,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
        default_response_class=JSONResponse,
    )
    
    # Setup middleware
    setup_middleware(app, settings)
    
    # Setup exception handlers
    setup_exception_handlers(app)
    
    # Include routers
    app.include_router(router)
    
    # Root endpoint
    @app.get("/", include_in_schema=False)
    async def root():
        """Root endpoint."""
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.app_environment,
            "docs": "/docs" if not settings.is_production else None,
            "api": "/api/v1"
        }
    
    logger.info(
        "application_created",
        title=settings.app_name,
        version=settings.app_version
    )
    
    return app


# Global app instance untuk uvicorn
app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    
    uvicorn.run(
        "linkedin_generator.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
        workers=settings.workers if not settings.is_development else 1,
        log_level=settings.log_level.lower()
    )

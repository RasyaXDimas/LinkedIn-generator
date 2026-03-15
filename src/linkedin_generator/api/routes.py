"""
FastAPI API Routes.

Endpoints:
- POST /api/v1/generate - Generate LinkedIn content
- GET /api/v1/health - Health check
- GET /api/v1/tones - List available tones
- GET /api/v1/templates - List content templates (v2)
"""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request, status

from ..application.services import ContentGenerationService
from ..config import Settings
from ..domain.entities import ContentRequest, GeneratedContent, HealthStatus
from ..infrastructure.logging_config import get_logger
from .dependencies import (
    get_client_ip,
    get_content_service,
    get_request_id,
    get_settings,
    rate_limit_dependency,
)


logger = get_logger(__name__)

# Create router dengan prefix dan tags
router = APIRouter(
    prefix="/api/v1",
    tags=["content-generation"],
    responses={
        404: {"description": "Not found"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Internal server error"},
    },
)


@router.post(
    "/generate",
    response_model=GeneratedContent,
    status_code=status.HTTP_200_OK,
    summary="Generate LinkedIn Content",
    description="""
    Generate LinkedIn post content berdasarkan aktivitas dan achievement.
    
    Mendukung multiple tone styles dan bahasa (Indonesia/English).
    
    **Tone Options:**
    - `professional`: Formal, data-driven
    - `casual`: Friendly, conversational
    - `storytelling`: Narrative, emotional
    - `inspirational`: Motivational, uplifting
    """,
    response_description="Generated LinkedIn content dengan hook, body, dan hashtags"
)
async def generate_content(
    request: Request,
    content_request: ContentRequest,
    service: ContentGenerationService = Depends(get_content_service),
    settings: Settings = Depends(get_settings),
    _: None = Depends(rate_limit_dependency)
) -> GeneratedContent:
    """
    Generate LinkedIn content.
    
    Args:
        request: FastAPI request
        content_request: Content generation request
        service: Content generation service
        settings: Application settings
        _: Rate limiter dependency
        
    Returns:
        GeneratedContent dengan hasil generation
    """
    request_id = await get_request_id(request)
    client_ip = await get_client_ip(request)
    
    logger.info(
        "generate_content_request",
        request_id=request_id,
        client_ip=client_ip,
        tone=content_request.tone if isinstance(content_request.tone, str) else content_request.tone.value,
        language=content_request.language if isinstance(content_request.language, str) else content_request.language.value
    )
    
    # Generate content
    result = await service.generate(content_request)
    
    # Add request ID ke metadata
    result.metadata["request_id"] = request_id
    
    logger.info(
        "generate_content_success",
        request_id=request_id,
        character_count=result.character_count,
        engagement=result.estimated_engagement
    )
    
    return result


@router.get(
    "/health",
    response_model=HealthStatus,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check health status dari application dan dependencies",
    response_description="Health status dengan component details"
)
async def health_check(
    service: ContentGenerationService = Depends(get_content_service),
    settings: Settings = Depends(get_settings)
) -> HealthStatus:
    """
    Health check endpoint.
    
    Returns:
        HealthStatus dengan overall status dan component details
    """
    logger.debug("health_check_requested")
    
    health_status = await service.get_health_status()
    
    logger.debug(
        "health_check_completed",
        status=health_status.status
    )
    
    return health_status


@router.get(
    "/tones",
    response_model=List[Dict[str, str]],
    status_code=status.HTTP_200_OK,
    summary="List Available Tones",
    description="Get list of available tone styles untuk content generation",
    response_description="List of tone options dengan descriptions"
)
async def list_tones(
    service: ContentGenerationService = Depends(get_content_service)
) -> List[Dict[str, str]]:
    """
    List available tone styles.
    
    Returns:
        List of tone dictionaries dengan id, name, dan description
    """
    logger.debug("list_tones_requested")
    
    tones = service.get_available_tones()
    
    logger.debug("list_tones_completed", count=len(tones))
    
    return tones


@router.get(
    "/templates",
    response_model=List[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="List Content Templates",
    description="Get list of content templates (placeholder untuk v2)",
    response_description="List of content templates"
)
async def list_templates() -> List[Dict[str, Any]]:
    """
    List content templates.
    
    Note: Placeholder untuk v2. Saat ini return empty list.
    
    Returns:
        List of template dictionaries
    """
    logger.debug("list_templates_requested")
    
    # Placeholder - akan diimplementasikan di v2 dengan database
    templates = [
        {
            "id": "achievement-pro",
            "name": "Achievement - Professional",
            "description": "Share professional achievements dengan tone formal",
            "tone": "professional",
            "content_type": "achievement",
            "available": False  # Mark sebagai coming soon
        },
        {
            "id": "announcement-casual",
            "name": "Announcement - Casual",
            "description": "Announce news atau updates dengan tone friendly",
            "tone": "casual",
            "content_type": "announcement",
            "available": False
        },
        {
            "id": "insight-storytelling",
            "name": "Insight - Storytelling",
            "description": "Share insights melalui narrative storytelling",
            "tone": "storytelling",
            "content_type": "insight",
            "available": False
        }
    ]
    
    return templates


@router.get(
    "/",
    response_model=Dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="API Root",
    description="Root endpoint untuk API info",
    include_in_schema=False  # Hide dari docs
)
async def api_root() -> Dict[str, str]:
    """
    API root endpoint.
    
    Returns:
        API info
    """
    return {
        "name": "LinkedIn Generator API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

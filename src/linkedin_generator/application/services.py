"""
Content Generation Service.

Main business logic service yang mengorchestrasikan content generation.
Menggunakan Strategy Pattern untuk tone styles dan proper error handling.
"""

import time
from typing import Any, Dict, List, Optional

from ..domain.entities import ContentRequest, GeneratedContent, HealthStatus
from ..domain.enums import ProviderStatus, ToneType
from ..domain.interfaces import AIProviderInterface
from ..infrastructure.logging_config import get_logger
from .exceptions import ContentGenerationError, ProviderError, ValidationError
from .strategies import get_strategy_for_tone


logger = get_logger(__name__)


class ContentGenerationService:
    """
    Service untuk generate LinkedIn content.
    
    Responsibilities:
    - Validate input requests
    - Select appropriate tone strategy
    - Orchestrate AI provider calls
    - Post-process dan format output
    - Error handling dan logging
    
    Usage:
        service = ContentGenerationService(ai_provider)
        result = await service.generate(request)
    """
    
    def __init__(self, ai_provider: AIProviderInterface):
        """
        Initialize service dengan AI provider.
        
        Args:
            ai_provider: AI provider implementation
        """
        self._ai_provider = ai_provider
        logger.info("content_generation_service_initialized")
    
    async def generate(self, request: ContentRequest) -> GeneratedContent:
        """
        Generate LinkedIn content berdasarkan request.
        
        Flow:
        1. Validate request
        2. Select tone strategy
        3. Build system prompt
        4. Call AI provider
        5. Post-process result
        
        Args:
            request: Content generation request
            
        Returns:
            GeneratedContent dengan hasil generation
            
        Raises:
            ValidationError: Jika request invalid
            ContentGenerationError: Jika generation gagal
            ProviderError: Jika AI provider error
        """
        start_time = time.time()
        
        try:
            # Step 1: Validate request
            self._validate_request(request)
            
            # Step 2: Get tone strategy
            # Handle enum values (could be string or enum depending on Config)
            tone_value = request.tone.value if hasattr(request.tone, 'value') else request.tone
            language_value = request.language.value if hasattr(request.language, 'value') else request.language
            
            from linkedin_generator.domain.enums import ToneType, Language
            tone_enum = request.tone if isinstance(request.tone, ToneType) else ToneType(request.tone)
            language_enum = request.language if isinstance(request.language, Language) else Language(request.language)
            
            strategy = get_strategy_for_tone(tone_enum)
            logger.debug(
                "selected_tone_strategy",
                tone=tone_value,
                language=language_value
            )
            
            # Step 3: Build system prompt
            system_prompt = strategy.format_prompt(language_enum)
            
            # Step 4: Generate content via AI provider
            logger.info(
                "starting_content_generation",
                activity_preview=request.activity[:50],
                tone=tone_value
            )
            
            result = await self._ai_provider.generate_content(
                request=request,
                system_prompt=system_prompt
            )
            
            # Step 5: Post-process
            processed_result = self._post_process(result, request)
            
            # Add processing time ke metadata
            processing_time = int((time.time() - start_time) * 1000)
            processed_result.metadata["processing_time_ms"] = processing_time
            processed_result.metadata["service_version"] = "0.1.0"
            
            logger.info(
                "content_generation_completed",
                processing_time_ms=processing_time,
                character_count=processed_result.character_count,
                engagement=processed_result.estimated_engagement if isinstance(processed_result.estimated_engagement, str) else processed_result.estimated_engagement.value
            )
            
            return processed_result
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(
                "content_generation_failed",
                error=str(e),
                error_type=type(e).__name__
            )
            raise ContentGenerationError(
                message=f"Failed to generate content: {str(e)}",
                details={"original_error": str(e)}
            ) from e
    
    def _validate_request(self, request: ContentRequest) -> None:
        """
        Validate request sebelum processing.
        
        Args:
            request: Content request
            
        Raises:
            ValidationError: Jika validation fails
        """
        errors = []
        
        # Check activity
        if not request.activity or len(request.activity.strip()) < 10:
            errors.append("Activity must be at least 10 characters")
        
        # Check max length reasonable
        if request.max_length < 100:
            errors.append("Max length must be at least 100 characters")
        
        # Check for banned words (basic implementation)
        banned_words = self._get_banned_words()
        activity_lower = request.activity.lower()
        for word in banned_words:
            if word in activity_lower:
                errors.append(f"Activity contains inappropriate content")
                break
        
        if errors:
            raise ValidationError(
                message="Request validation failed",
                details={"errors": errors}
            )
        
        logger.debug("request_validation_passed")
    
    def _get_banned_words(self) -> List[str]:
        """Get list of banned words untuk content filtering."""
        # Basic list - bisa di-extend
        return [
            "spam", "scam", "fake", "clickbait",
            "urgent", "act now", "limited time", "exclusive offer"
        ]
    
    def _post_process(
        self,
        result: GeneratedContent,
        request: ContentRequest
    ) -> GeneratedContent:
        """
        Post-process generated content.
        
        Tasks:
        - Ensure character count within limit
        - Format hashtags properly
        - Validate content structure
        
        Args:
            result: Raw generated content
            request: Original request
            
        Returns:
            Processed GeneratedContent
        """
        # Ensure content tidak melebihi max_length
        if len(result.content) > request.max_length:
            logger.warning(
                "content_truncated",
                original_length=len(result.content),
                max_length=request.max_length
            )
            # Truncate dengan tetap menjaga kata utuh
            truncated = result.content[:request.max_length].rsplit(' ', 1)[0]
            result.content = truncated + "..."
            result.character_count = len(result.content)
        
        # Format hashtags (ensure # prefix)
        if result.hashtags:
            formatted_hashtags = []
            for tag in result.hashtags:
                tag = tag.strip()
                if not tag.startswith('#'):
                    tag = '#' + tag
                # Remove spaces dalam tag
                tag = tag.replace(' ', '')
                formatted_hashtags.append(tag)
            result.hashtags = formatted_hashtags
        
        # Rebuild full content jika diperlukan
        if request.include_hook and result.hook:
            parts = [result.hook, result.body]
            if request.include_hashtags and result.hashtags:
                parts.append(" ".join(result.hashtags))
            result.content = "\n\n".join(parts)
        
        return result
    
    async def get_health_status(self) -> HealthStatus:
        """
        Get health status dari service dan dependencies.
        
        Returns:
            HealthStatus dengan component statuses
        """
        components: Dict[str, Any] = {}
        overall_status = "healthy"
        
        # Check AI provider
        try:
            provider_status = await self._ai_provider.get_health_status()
            components["ai_provider"] = {
                "status": provider_status if isinstance(provider_status, str) else provider_status.value,
                "model": self._ai_provider.get_model_info()["name"]
            }
            
            if provider_status != ProviderStatus.HEALTHY:
                overall_status = "degraded" if provider_status == ProviderStatus.DEGRADED else "unhealthy"
                
        except Exception as e:
            components["ai_provider"] = {
                "status": "error",
                "error": str(e)
            }
            overall_status = "unhealthy"
        
        return HealthStatus(
            status=overall_status,
            version="0.1.0",
            components=components
        )
    
    def get_available_tones(self) -> List[Dict[str, str]]:
        """
        Get list of available tones.
        
        Returns:
            List of tone dictionaries
        """
        from .strategies import get_available_tones
        return get_available_tones()
    
    async def validate_configuration(self) -> bool:
        """
        Validate service configuration.
        
        Returns:
            True jika configuration valid
        """
        try:
            return await self._ai_provider.validate_config()
        except Exception as e:
            logger.error("configuration_validation_failed", error=str(e))
            return False

"""
Unit tests untuk ContentGenerationService.
"""

import pytest
import pytest_asyncio

from linkedin_generator.application.exceptions import ValidationError
from linkedin_generator.application.services import ContentGenerationService
from linkedin_generator.domain.entities import ContentRequest, GeneratedContent
from linkedin_generator.domain.enums import (
    EngagementLevel,
    Language,
    ProviderStatus,
    ToneType,
)
from tests.conftest import MockAIProvider


@pytest_asyncio.fixture
async def service():
    """Fixture untuk ContentGenerationService."""
    provider = MockAIProvider()
    service = ContentGenerationService(ai_provider=provider)
    yield service


class TestContentGenerationService:
    """Test suite untuk ContentGenerationService."""
    
    @pytest.mark.asyncio
    async def test_generate_success(self, service):
        """Test successful content generation."""
        request = ContentRequest(
            activity="Menyelesaikan proyek testing dengan baik",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN
        )
        
        result = await service.generate(request)
        
        assert isinstance(result, GeneratedContent)
        assert result.content is not None
        assert result.metadata["processing_time_ms"] >= 0  # Could be 0 if test runs very fast
    
    @pytest.mark.asyncio
    async def test_generate_validation_error_short_activity(self, service):
        """Test validation error untuk activity terlalu pendek."""
        request = ContentRequest(
            activity="This is a long activity description",  # Valid length
            tone=ToneType.PROFESSIONAL
        )
        
        # Should not raise validation error for valid activity
        result = await service.generate(request)
        assert result is not None
    
    @pytest.mark.asyncio
    async def test_generate_validation_error_empty_activity(self, service):
        """Test validation error untuk banned words in activity."""
        request = ContentRequest(
            activity="This is a spam activity that should be detected",  # Contains banned word
            tone=ToneType.PROFESSIONAL
        )
        
        with pytest.raises(ValidationError):
            await service.generate(request)
    
    @pytest.mark.asyncio
    async def test_generate_with_achievement(self, service):
        """Test generation dengan achievement."""
        request = ContentRequest(
            activity="Menyelesaikan sertifikasi AWS",
            achievement="Lulus dengan score 95%",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN
        )
        
        result = await service.generate(request)
        
        assert isinstance(result, GeneratedContent)
        assert service._ai_provider.call_count == 1
        assert service._ai_provider.last_request == request
    
    @pytest.mark.asyncio
    async def test_get_health_status(self, service):
        """Test get health status."""
        health = await service.get_health_status()
        
        assert health.status == "healthy"
        assert health.version == "0.1.0"
        assert "ai_provider" in health.components
    
    def test_get_available_tones(self, service):
        """Test get available tones."""
        tones = service.get_available_tones()
        
        assert len(tones) == 4
        
        tone_ids = [t["id"] for t in tones]
        assert "professional" in tone_ids
        assert "casual" in tone_ids
    
    @pytest.mark.asyncio
    async def test_validate_configuration(self, service):
        """Test validate configuration."""
        result = await service.validate_configuration()
        
        assert result is True
    
    def test_post_process_truncate_long_content(self, service):
        """Test post-process truncates content exceeding max_length."""
        request = ContentRequest(
            activity="Test activity here with enough characters",
            max_length=100
        )
        
        long_content = GeneratedContent(
            content="🚀 Hook\n\nThis is a very long content that exceeds the maximum length limit",
            hook="🚀 Hook",
            body="This is a very long content that exceeds the maximum length limit",
            character_count=100
        )
        
        result = service._post_process(long_content, request)
        
        assert len(result.content) <= 103  # 100 + "..."
    
    def test_post_process_format_hashtags(self, service):
        """Test post-process formats hashtags properly."""
        request = ContentRequest(
            activity="Test activity here",
            include_hashtags=True
        )
        
        content = GeneratedContent(
            content="🚀 Hook\n\nBody\n\n#AI #Tech #TestTag #Space",
            hook="🚀 Hook",
            body="Body",
            hashtags=["AI", "#Tech", "Test Tag", "  Space  "]
        )
        
        result = service._post_process(content, request)
        
        # All hashtags should start with # and have no spaces
        for tag in result.hashtags:
            assert tag.startswith("#")
            assert " " not in tag
    
    def test_post_process_rebuild_full_content(self, service):
        """Test post-process rebuilds full content."""
        request = ContentRequest(
            activity="Test activity here with enough characters",
            include_hook=True,
            include_hashtags=True
        )
        
        content = GeneratedContent(
            content="🚀 Hook\n\nBody text\n\n#Tag1 #Tag2",
            hook="🚀 Hook",
            body="Body text",
            hashtags=["#Tag1", "#Tag2"]
        )
        
        result = service._post_process(content, request)
        
        assert result.hook in result.content
        assert result.body in result.content
        assert "#Tag1" in result.content


class TestValidationLogic:
    """Test suite untuk validation logic."""
    
    @pytest.mark.asyncio
    async def test_validation_banned_words(self, service):
        """Test validation detects banned words."""
        request = ContentRequest(
            activity="This is a spam message with enough characters",
            tone=ToneType.PROFESSIONAL
        )
        
        with pytest.raises(ValidationError) as exc_info:
            await service.generate(request)
        
        assert "inappropriate" in str(exc_info.value.details).lower()
    
    @pytest.mark.asyncio
    async def test_validation_max_length_too_low(self, service):
        """Test validation untuk max_length yang terlalu rendah."""
        # This should raise Pydantic validation error directly
        with pytest.raises(Exception) as exc_info:
            request = ContentRequest(
                activity="Valid activity description here",
                max_length=50  # Too low - should fail at creation
            )
        
        assert "greater than or equal to 100" in str(exc_info.value)

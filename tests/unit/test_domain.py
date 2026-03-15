"""
Unit tests untuk domain layer.

Mencakup:
    - ContentRequest validation
    - GeneratedContent validation
    - Enum validation
    - Sanitization logic
"""

import pytest
from pydantic import ValidationError

from linkedin_generator.domain.entities import (
    ContentRequest,
    GeneratedContent,
    HealthStatus,
    Template
)
from linkedin_generator.domain.enums import (
    ContentType,
    EngagementLevel,
    Language,
    ProviderStatus,
    ToneType
)


class TestContentRequest:
    """Test suite untuk ContentRequest entity."""
    
    def test_valid_content_request(self):
        """Test membuat ContentRequest dengan data valid."""
        request = ContentRequest(
            activity="Menyelesaikan proyek besar dengan tim",
            achievement="Deliver on time dengan kualitas tinggi",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN
        )
        
        assert request.activity == "Menyelesaikan proyek besar dengan tim"
        assert request.achievement == "Deliver on time dengan kualitas tinggi"
        assert request.tone == ToneType.PROFESSIONAL
        assert request.language == Language.INDONESIAN
        assert request.include_hashtags is True
        assert request.include_hook is True
    
    def test_minimum_valid_activity(self):
        """Test minimum valid activity length (10 chars)."""
        request = ContentRequest(activity="1234567890")  # Exactly 10 chars
        assert len(request.activity) >= 10
    
    def test_activity_too_short(self):
        """Test activity yang terlalu pendek akan rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ContentRequest(activity="Short")
        
        assert "activity" in str(exc_info.value)
    
    def test_activity_xss_sanitization(self):
        """Test XSS sanitization pada activity."""
        request = ContentRequest(
            activity="<script>alert('xss')</script>Valid activity description here"
        )
        
        # Script tags should be removed
        assert "<script>" not in request.activity
        assert "</script>" not in request.activity
    
    def test_achievement_xss_sanitization(self):
        """Test XSS sanitization pada achievement."""
        request = ContentRequest(
            activity="Valid activity description here enough length",
            achievement="<img src=x onerror=alert('xss')>Achievement text"
        )
        
        # HTML tags should be removed
        assert "<img" not in request.achievement
        assert "onerror" not in request.achievement
    
    def test_activity_achievement_identical(self):
        """Test validasi activity dan achievement tidak boleh identik."""
        with pytest.raises(ValidationError) as exc_info:
            ContentRequest(
                activity="Same text here enough",
                achievement="Same text here enough"
            )
        
        assert "identical" in str(exc_info.value).lower()
    
    def test_default_values(self):
        """Test default values untuk optional fields."""
        request = ContentRequest(activity="Valid activity here")
        
        assert request.tone == ToneType.PROFESSIONAL
        assert request.language == Language.INDONESIAN
        assert request.content_type == ContentType.ACHIEVEMENT
        assert request.include_hashtags is True
        assert request.include_hook is True
        assert request.max_length == 1500
    
    def test_max_length_validation(self):
        """Test max_length validation."""
        # Valid: within range
        request = ContentRequest(
            activity="Valid activity here",
            max_length=2000
        )
        assert request.max_length == 2000
        
        # Invalid: too high
        with pytest.raises(ValidationError):
            ContentRequest(
                activity="Valid activity here",
                max_length=4000  # Exceeds 3000 limit
            )
        
        # Invalid: too low
        with pytest.raises(ValidationError):
            ContentRequest(
                activity="Valid activity here",
                max_length=50  # Below 100 minimum
            )
    
    def test_to_prompt_context(self):
        """Test konversi ke prompt context."""
        request = ContentRequest(
            activity="Menyelesaikan sertifikasi AWS",
            achievement="Lulus dengan score 95%",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN,
            content_type=ContentType.ACHIEVEMENT
        )
        
        context = request.to_prompt_context()
        
        assert "Activity: Menyelesaikan sertifikasi AWS" in context
        assert "Achievement: Lulus dengan score 95%" in context
        assert "Tone: professional" in context
        assert "Language: id" in context
        assert "Content Type: achievement" in context


class TestGeneratedContent:
    """Test suite untuk GeneratedContent entity."""
    
    def test_valid_generated_content(self):
        """Test membuat GeneratedContent dengan data valid."""
        content = GeneratedContent(
            content="🚀 Attention hook\n\nMain body content\n\n#Tag1 #Tag2",
            hook="🚀 Attention hook",
            body="Main body content",
            hashtags=["#Tag1", "#Tag2"],
            estimated_engagement=EngagementLevel.HIGH
        )
        
        assert "🚀 Attention hook" in content.content
        assert content.hook == "🚀 Attention hook"
        assert content.body == "Main body content"
        assert content.hashtags == ["#Tag1", "#Tag2"]
        assert content.estimated_engagement == EngagementLevel.HIGH
        # character_count is auto-calculated from content length
        assert content.character_count == len(content.content)
    
    def test_character_count_auto_calculation(self):
        """Test auto-calculation character count."""
        content = GeneratedContent(
            content="Hello World",
            body="Hello World",
            character_count=0  # Will be auto-calculated
        )
        
        assert content.character_count == 11
    
    def test_get_preview(self):
        """Test get_preview method."""
        content = GeneratedContent(
            content="🚀 Hook\n\nThis is a very long content that exceeds the preview limit",
            hook="🚀 Hook",
            body="This is a very long content that exceeds the preview limit"
        )
        
        preview = content.get_preview(max_length=20)
        assert len(preview) <= 23  # 20 + "..."
        assert preview.endswith("...")
    
    def test_get_preview_short_content(self):
        """Test get_preview dengan content pendek."""
        content = GeneratedContent(
            content="🚀 Hook\n\nShort content here",
            hook="🚀 Hook",
            body="Short content here"
        )
        
        preview = content.get_preview(max_length=100)
        assert preview == content.content
        assert not preview.endswith("...")
    
    def test_get_hashtag_string(self):
        """Test get_hashtag_string method."""
        content = GeneratedContent(
            content="🚀 Hook\n\nBody\n\n#AI #LinkedIn #Tech",
            hook="🚀 Hook",
            body="Body",
            hashtags=["#AI", "#LinkedIn", "#Tech"]
        )
        
        hashtag_str = content.get_hashtag_string()
        assert hashtag_str == "#AI #LinkedIn #Tech"
    
    def test_content_structure_validation(self):
        """Test validasi struktur konten konsisten."""
        # Valid: hook dan body ada dalam content
        content = GeneratedContent(
            content="🚀 Hook\n\nBody text here\n\n#Tag",
            hook="🚀 Hook",
            body="Body text here"
        )
        assert content.hook in content.content
        assert content.body in content.content
    
    def test_empty_hashtags(self):
        """Test dengan empty hashtags list."""
        content = GeneratedContent(
            content="🚀 Hook\n\nContent without hashtags",
            hook="🚀 Hook",
            body="Content without hashtags",
            hashtags=[]
        )
        
        assert content.hashtags == []
        assert content.get_hashtag_string() == ""


class TestEnums:
    """Test suite untuk enumerations."""
    
    def test_tone_type_values(self):
        """Test ToneType enum values."""
        assert ToneType.PROFESSIONAL.value == "professional"
        assert ToneType.CASUAL.value == "casual"
        assert ToneType.STORYTELLING.value == "storytelling"
        assert ToneType.INSPIRATIONAL.value == "inspirational"
    
    def test_language_values(self):
        """Test Language enum values."""
        assert Language.INDONESIAN.value == "id"
        assert Language.ENGLISH.value == "en"
    
    def test_content_type_values(self):
        """Test ContentType enum values."""
        assert ContentType.ACHIEVEMENT.value == "achievement"
        assert ContentType.ANNOUNCEMENT.value == "announcement"
        assert ContentType.INSIGHT.value == "insight"
        assert ContentType.STORY.value == "story"
        assert ContentType.QUESTION.value == "question"
    
    def test_engagement_level_values(self):
        """Test EngagementLevel enum values."""
        assert EngagementLevel.LOW.value == "low"
        assert EngagementLevel.MEDIUM.value == "medium"
        assert EngagementLevel.HIGH.value == "high"
    
    def test_provider_status_values(self):
        """Test ProviderStatus enum values."""
        assert ProviderStatus.HEALTHY.value == "healthy"
        assert ProviderStatus.DEGRADED.value == "degraded"
        assert ProviderStatus.UNAVAILABLE.value == "unavailable"


class TestTemplate:
    """Test suite untuk Template entity."""
    
    def test_valid_template(self):
        """Test membuat Template dengan data valid."""
        from datetime import datetime
        
        template = Template(
            id="achievement-pro",
            name="Achievement Professional",
            description="Template untuk achievement dengan tone professional",
            tone=ToneType.PROFESSIONAL,
            content_type=ContentType.ACHIEVEMENT,
            system_prompt="You are a professional writer with expertise in creating LinkedIn content...",
            example="Example output here"
        )
        
        assert template.id == "achievement-pro"
        assert template.name == "Achievement Professional"
        assert template.is_active is True
    
    def test_template_validation(self):
        """Test template validation."""
        # System prompt terlalu pendek
        with pytest.raises(ValidationError):
            Template(
                id="test",
                name="Test",
                description="Description",
                tone=ToneType.PROFESSIONAL,
                content_type=ContentType.ACHIEVEMENT,
                system_prompt="Short"  # Less than 50 chars
            )


class TestHealthStatus:
    """Test suite untuk HealthStatus entity."""
    
    def test_health_status(self):
        """Test membuat HealthStatus."""
        status = HealthStatus(
            status="healthy",
            version="0.1.0",
            components={
                "database": {"status": "up"},
                "api": {"status": "up"}
            }
        )
        
        assert status.status == "healthy"
        assert status.version == "0.1.0"
        assert status.components["database"]["status"] == "up"

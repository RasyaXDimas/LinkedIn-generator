"""Enumerations for domain models."""

from enum import Enum


class ToneType(str, Enum):
    """
    Tone style untuk LinkedIn content generation.
    
    Setiap tone memiliki karakteristik:
    - PROFESSIONAL: Formal, data-driven, authoritative
    - CASUAL: Friendly, conversational, approachable
    - STORYTELLING: Narrative, emotional, engaging
    - INSPIRATIONAL: Motivational, uplifting, visionary
    """
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    STORYTELLING = "storytelling"
    INSPIRATIONAL = "inspirational"


class Language(str, Enum):
    """Supported languages untuk content generation."""
    INDONESIAN = "id"
    ENGLISH = "en"


class ContentType(str, Enum):
    """Jenis konten LinkedIn yang dapat digenerate."""
    ACHIEVEMENT = "achievement"
    ANNOUNCEMENT = "announcement"
    INSIGHT = "insight"
    STORY = "story"
    QUESTION = "question"


class EngagementLevel(str, Enum):
    """Estimated engagement level untuk generated content."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ProviderStatus(str, Enum):
    """Status dari AI provider."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"

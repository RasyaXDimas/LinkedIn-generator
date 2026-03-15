"""
Unit tests untuk tone strategies.
"""

import pytest

from linkedin_generator.application.strategies import (
    CasualStrategy,
    InspirationalStrategy,
    ProfessionalStrategy,
    StorytellingStrategy,
    get_available_tones,
    get_strategy_for_tone,
)
from linkedin_generator.domain.enums import Language, ToneType


class TestProfessionalStrategy:
    """Test suite untuk ProfessionalStrategy."""
    
    def test_tone_type(self):
        """Test tone type property."""
        strategy = ProfessionalStrategy()
        assert strategy.tone_type == ToneType.PROFESSIONAL
    
    def test_get_system_prompt_indonesian(self):
        """Test system prompt dalam Bahasa Indonesia."""
        strategy = ProfessionalStrategy()
        prompt = strategy.get_system_prompt(Language.INDONESIAN)
        
        assert "PROFESIONAL" in prompt or "profesional" in prompt.lower()
        assert "formal" in prompt.lower()
    
    def test_get_system_prompt_english(self):
        """Test system prompt dalam English."""
        strategy = ProfessionalStrategy()
        prompt = strategy.get_system_prompt(Language.ENGLISH)
        
        assert "PROFESSIONAL" in prompt or "professional" in prompt.lower()
        assert "formal" in prompt.lower()
    
    def test_get_guidelines(self):
        """Test guidelines."""
        strategy = ProfessionalStrategy()
        guidelines = strategy.get_guidelines()
        
        assert len(guidelines) > 0
        assert any("professional" in g.lower() for g in guidelines)


class TestCasualStrategy:
    """Test suite untuk CasualStrategy."""
    
    def test_tone_type(self):
        """Test tone type property."""
        strategy = CasualStrategy()
        assert strategy.tone_type == ToneType.CASUAL
    
    def test_get_system_prompt(self):
        """Test system prompt."""
        strategy = CasualStrategy()
        prompt = strategy.get_system_prompt(Language.ENGLISH)
        
        assert "CASUAL" in prompt or "casual" in prompt.lower()
        assert "conversational" in prompt.lower()


class TestStorytellingStrategy:
    """Test suite untuk StorytellingStrategy."""
    
    def test_tone_type(self):
        """Test tone type property."""
        strategy = StorytellingStrategy()
        assert strategy.tone_type == ToneType.STORYTELLING
    
    def test_get_system_prompt(self):
        """Test system prompt."""
        strategy = StorytellingStrategy()
        prompt = strategy.get_system_prompt(Language.ENGLISH)
        
        assert "STORYTELLING" in prompt or "storytelling" in prompt.lower()
        assert "narrative" in prompt.lower()
    
    def test_get_guidelines(self):
        """Test storytelling guidelines."""
        strategy = StorytellingStrategy()
        guidelines = strategy.get_guidelines()
        
        assert any("story" in g.lower() for g in guidelines)


class TestInspirationalStrategy:
    """Test suite untuk InspirationalStrategy."""
    
    def test_tone_type(self):
        """Test tone type property."""
        strategy = InspirationalStrategy()
        assert strategy.tone_type == ToneType.INSPIRATIONAL
    
    def test_get_system_prompt(self):
        """Test system prompt."""
        strategy = InspirationalStrategy()
        prompt = strategy.get_system_prompt(Language.ENGLISH)
        
        assert "INSPIRATIONAL" in prompt or "inspirational" in prompt.lower()
        assert "motivational" in prompt.lower()


class TestStrategyRegistry:
    """Test suite untuk strategy registry functions."""
    
    def test_get_strategy_for_tone_professional(self):
        """Test getting professional strategy."""
        strategy = get_strategy_for_tone(ToneType.PROFESSIONAL)
        assert isinstance(strategy, ProfessionalStrategy)
    
    def test_get_strategy_for_tone_casual(self):
        """Test getting casual strategy."""
        strategy = get_strategy_for_tone(ToneType.CASUAL)
        assert isinstance(strategy, CasualStrategy)
    
    def test_get_strategy_for_tone_storytelling(self):
        """Test getting storytelling strategy."""
        strategy = get_strategy_for_tone(ToneType.STORYTELLING)
        assert isinstance(strategy, StorytellingStrategy)
    
    def test_get_strategy_for_tone_inspirational(self):
        """Test getting inspirational strategy."""
        strategy = get_strategy_for_tone(ToneType.INSPIRATIONAL)
        assert isinstance(strategy, InspirationalStrategy)
    
    def test_get_strategy_for_invalid_tone(self):
        """Test getting strategy untuk invalid tone."""
        with pytest.raises(ValueError) as exc_info:
            get_strategy_for_tone("invalid")
        
        assert "Unknown tone" in str(exc_info.value)
    
    def test_get_available_tones(self):
        """Test getting available tones."""
        tones = get_available_tones()
        
        assert len(tones) == 4
        
        # Check structure
        for tone in tones:
            assert "id" in tone
            assert "name" in tone
            assert "description" in tone
        
        # Check all tones present
        tone_ids = [t["id"] for t in tones]
        assert "professional" in tone_ids
        assert "casual" in tone_ids
        assert "storytelling" in tone_ids
        assert "inspirational" in tone_ids


class TestFormatPrompt:
    """Test suite untuk format_prompt method."""
    
    def test_format_prompt_includes_guidelines(self):
        """Test formatted prompt includes guidelines."""
        strategy = ProfessionalStrategy()
        prompt = strategy.format_prompt(Language.ENGLISH)
        
        assert "Guidelines:" in prompt
        guidelines = strategy.get_guidelines()
        for guideline in guidelines:
            assert guideline in prompt

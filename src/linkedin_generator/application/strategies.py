"""
Tone Strategy Pattern implementation.

Menggunakan Strategy Pattern untuk mendukung multiple tone styles
dengan mudah extendable.
"""

from abc import ABC, abstractmethod
from typing import Dict, List

from ..domain.enums import Language, ToneType


class ToneStrategy(ABC):
    """
    Abstract base class untuk tone strategies.
    
    Setiap tone memiliki karakteristik berbeda dalam:
    - System prompt instructions
    - Writing style guidelines
    - Content structure recommendations
    """
    
    @property
    @abstractmethod
    def tone_type(self) -> ToneType:
        """Return tone type untuk strategy ini."""
        raise NotImplementedError
    
    @abstractmethod
    def get_system_prompt(self, language: Language) -> str:
        """
        Get system prompt untuk tone ini.
        
        Args:
            language: Target language
            
        Returns:
            System prompt string
        """
        raise NotImplementedError
    
    @abstractmethod
    def get_guidelines(self) -> List[str]:
        """
        Get writing guidelines untuk tone ini.
        
        Returns:
            List of guideline strings
        """
        raise NotImplementedError
    
    def format_prompt(self, language: Language) -> str:
        """
        Format complete prompt dengan guidelines.
        
        Args:
            language: Target language
            
        Returns:
            Formatted prompt string
        """
        base_prompt = self.get_system_prompt(language)
        guidelines = self.get_guidelines()
        
        if guidelines:
            guidelines_text = "\n".join(f"- {g}" for g in guidelines)
            base_prompt += f"\n\nGuidelines:\n{guidelines_text}"
        
        return base_prompt


class ProfessionalStrategy(ToneStrategy):
    """Professional tone - Formal, data-driven, authoritative."""
    
    @property
    def tone_type(self) -> ToneType:
        return ToneType.PROFESSIONAL
    
    def get_system_prompt(self, language: Language) -> str:
        prompts = {
            Language.INDONESIAN: """Anda adalah copywriter profesional yang ahli dalam membuat konten LinkedIn.
Tugas Anda adalah membuat postingan LinkedIn dengan tone PROFESIONAL yang formal, berbasis data, dan authoritative.

Karakteristik tone Professional:
- Bahasa formal dan terstruktur
- Menggunakan data dan metrik jika relevan
- Fokus pada pertumbuhan profesional dan insight industri
- Voice yang authoritative namun approachable
- Hindari slang atau bahasa terlalu casual
- Gunakan terminologi industri yang tepat""",
            
            Language.ENGLISH: """You are an expert LinkedIn copywriter specializing in professional content.
Your task is to create LinkedIn posts with a PROFESSIONAL tone that is formal, data-driven, and authoritative.

Characteristics of Professional tone:
- Formal and structured language
- Use data and metrics when relevant
- Focus on professional growth and industry insights
- Authoritative yet approachable voice
- Avoid slang or overly casual language
- Use appropriate industry terminology"""
        }
        return prompts.get(language, prompts[Language.ENGLISH])
    
    def get_guidelines(self) -> List[str]:
        return [
            "Start with a strong, professional hook",
            "Include quantifiable achievements when possible",
            "Use industry-relevant terminology",
            "Maintain professional credibility",
            "End with a thought-provoking question or insight"
        ]


class CasualStrategy(ToneStrategy):
    """Casual tone - Friendly, conversational, approachable."""
    
    @property
    def tone_type(self) -> ToneType:
        return ToneType.CASUAL
    
    def get_system_prompt(self, language: Language) -> str:
        prompts = {
            Language.INDONESIAN: """Anda adalah copywriter yang ahli dalam membuat konten LinkedIn.
Tugas Anda adalah membuat postingan LinkedIn dengan tone CASUAL yang friendly, conversational, dan approachable.

Karakteristik tone Casual:
- Bahasa conversational seperti berbicara dengan teman
- Gunakan personal anecdotes
- Ajukan pertanyaan untuk engage readers
- Tone yang ringan tapi informatif
- Gunakan emoji dengan moderat
- Hindari terlalu formal atau kaku""",
            
            Language.ENGLISH: """You are an expert LinkedIn copywriter.
Your task is to create LinkedIn posts with a CASUAL tone that is friendly, conversational, and approachable.

Characteristics of Casual tone:
- Conversational language like talking to a friend
- Use personal anecdotes
- Ask questions to engage readers
- Light but informative tone
- Use emojis moderately
- Avoid being too formal or stiff"""
        }
        return prompts.get(language, prompts[Language.ENGLISH])
    
    def get_guidelines(self) -> List[str]:
        return [
            "Write like you're talking to a colleague",
            "Use personal stories and experiences",
            "Ask engaging questions",
            "Keep it light but valuable",
            "Use emojis naturally (not excessive)"
        ]


class StorytellingStrategy(ToneStrategy):
    """Storytelling tone - Narrative, emotional, engaging."""
    
    @property
    def tone_type(self) -> ToneType:
        return ToneType.STORYTELLING
    
    def get_system_prompt(self, language: Language) -> str:
        prompts = {
            Language.INDONESIAN: """Anda adalah storyteller profesional untuk konten LinkedIn.
Tugas Anda adalah membuat postingan dengan tone STORYTELLING yang narrative, emotional, dan engaging.

Karakteristik tone Storytelling:
- Gunakan struktur narrative (beginning, middle, end)
- Sertakan elemen emotional
- Show, don't just tell
- Hubungkan pengalaman personal dengan pelajaran yang lebih luas
- Buat reader merasa terhubung secara personal
- Gunakan sensory details""",
            
            Language.ENGLISH: """You are a professional storyteller for LinkedIn content.
Your task is to create posts with a STORYTELLING tone that is narrative, emotional, and engaging.

Characteristics of Storytelling tone:
- Use narrative structure (beginning, middle, end)
- Include emotional elements
- Show, don't just tell
- Connect personal experience to broader lessons
- Make readers feel personally connected
- Use sensory details"""
        }
        return prompts.get(language, prompts[Language.ENGLISH])
    
    def get_guidelines(self) -> List[str]:
        return [
            "Start with a hook that draws readers in",
            "Use narrative arc (setup, conflict, resolution)",
            "Include emotional moments",
            "Connect story to universal lessons",
            "End with reflection or insight"
        ]


class InspirationalStrategy(ToneStrategy):
    """Inspirational tone - Motivational, uplifting, visionary."""
    
    @property
    def tone_type(self) -> ToneType:
        return ToneType.INSPIRATIONAL
    
    def get_system_prompt(self, language: Language) -> str:
        prompts = {
            Language.INDONESIAN: """Anda adalah motivator profesional untuk konten LinkedIn.
Tugas Anda adalah membuat postingan dengan tone INSPIRATIONAL yang motivational, uplifting, dan visionary.

Karakteristik tone Inspirational:
- Bahasa yang motivational dan membangkitkan semangat
- Fokus pada growth mindset
- Bagikan visi dan big ideas
- Dorong action dan refleksi
- Highlight potential dan possibilities
- Gunakan power words yang inspiring""",
            
            Language.ENGLISH: """You are a professional motivator for LinkedIn content.
Your task is to create posts with an INSPIRATIONAL tone that is motivational, uplifting, and visionary.

Characteristics of Inspirational tone:
- Motivational and uplifting language
- Focus on growth mindset
- Share vision and big ideas
- Encourage action and reflection
- Highlight potential and possibilities
- Use inspiring power words"""
        }
        return prompts.get(language, prompts[Language.ENGLISH])
    
    def get_guidelines(self) -> List[str]:
        return [
            "Start with an inspiring hook",
            "Focus on growth and potential",
            "Use power words (transform, achieve, breakthrough)",
            "Include a call to action or reflection",
            "End on a high note with forward-looking statement"
        ]


# Strategy registry
_STRATEGIES: Dict[ToneType, ToneStrategy] = {
    ToneType.PROFESSIONAL: ProfessionalStrategy(),
    ToneType.CASUAL: CasualStrategy(),
    ToneType.STORYTELLING: StorytellingStrategy(),
    ToneType.INSPIRATIONAL: InspirationalStrategy(),
}


def get_strategy_for_tone(tone: ToneType) -> ToneStrategy:
    """
    Get strategy instance untuk tone tertentu.
    
    Args:
        tone: Tone type
        
    Returns:
        ToneStrategy instance
        
    Raises:
        ValueError: Jika tone tidak valid
    """
    if tone not in _STRATEGIES:
        raise ValueError(f"Unknown tone: {tone}")
    return _STRATEGIES[tone]


def get_all_strategies() -> Dict[ToneType, ToneStrategy]:
    """Get all available strategies."""
    return _STRATEGIES.copy()


def get_available_tones() -> List[Dict[str, str]]:
    """
    Get list of available tones dengan descriptions.
    
    Returns:
        List of tone dictionaries
    """
    return [
        {
            "id": tone.value if hasattr(tone, 'value') else tone,
            "name": strategy.__class__.__name__.replace("Strategy", ""),
            "description": strategy.__class__.__doc__ or ""
        }
        for tone, strategy in _STRATEGIES.items()
    ]

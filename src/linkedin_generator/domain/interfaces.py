"""
Abstract interfaces untuk domain layer.

Interfaces ini mendefinisikan contracts yang harus diimplementasikan
oleh infrastructure layer, memungkinkan loose coupling dan easy testing.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .entities import ContentRequest, GeneratedContent, HealthStatus, Template
from .enums import Language, ProviderStatus, ToneType


class AIProviderInterface(ABC):
    """
    Interface untuk AI content generation providers.
    
    Implementasi concrete:
        - OpenCodeGoProvider (infrastructure/ai_provider.py)
        - MockAIProvider (untuk testing)
    
    Usage:
        provider = OpenCodeGoProvider(config)
        content = await provider.generate_content(request)
    """
    
    @abstractmethod
    async def generate_content(
        self, 
        request: ContentRequest,
        system_prompt: Optional[str] = None
    ) -> GeneratedContent:
        """
        Generate LinkedIn content berdasarkan request.
        
        Args:
            request: ContentRequest dengan activity, tone, dll
            system_prompt: Optional custom system prompt
            
        Returns:
            GeneratedContent dengan konten yang di-generate
            
        Raises:
            AIProviderError: Jika terjadi error dari AI provider
            RateLimitError: Jika rate limit tercapai
            TimeoutError: Jika request timeout
        """
        raise NotImplementedError
    
    @abstractmethod
    async def validate_config(self) -> bool:
        """
        Validasi konfigurasi provider (API key, endpoint, dll).
        
        Returns:
            True jika konfigurasi valid
            
        Raises:
            ConfigurationError: Jika konfigurasi invalid
        """
        raise NotImplementedError
    
    @abstractmethod
    async def get_health_status(self) -> ProviderStatus:
        """
        Get health status dari provider.
        
        Returns:
            ProviderStatus enum value
        """
        raise NotImplementedError
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get informasi tentang model yang digunakan.
        
        Returns:
            Dictionary dengan model info (name, version, capabilities, dll)
        """
        raise NotImplementedError


class ContentRepositoryInterface(ABC):
    """
    Interface untuk content storage dan retrieval.
    
    Note: Interface ini untuk v2 (database persistence).
    v1 (MVP) tidak mengimplementasikan ini.
    
    Implementasi concrete (future):
        - PostgreSQLContentRepository
        - RedisContentRepository
    """
    
    @abstractmethod
    async def save(self, content: GeneratedContent) -> str:
        """
        Save generated content ke repository.
        
        Args:
            content: GeneratedContent yang akan disimpan
            
        Returns:
            ID dari saved content
        """
        raise NotImplementedError
    
    @abstractmethod
    async def get_by_id(self, content_id: str) -> Optional[GeneratedContent]:
        """
        Get content by ID.
        
        Args:
            content_id: Content identifier
            
        Returns:
            GeneratedContent atau None jika tidak ditemukan
        """
        raise NotImplementedError
    
    @abstractmethod
    async def list_recent(
        self, 
        limit: int = 10,
        offset: int = 0
    ) -> List[GeneratedContent]:
        """
        List recent generated content.
        
        Args:
            limit: Maximum items to return
            offset: Pagination offset
            
        Returns:
            List of GeneratedContent
        """
        raise NotImplementedError
    
    @abstractmethod
    async def delete(self, content_id: str) -> bool:
        """
        Delete content by ID.
        
        Args:
            content_id: Content identifier
            
        Returns:
            True jika berhasil dihapus
        """
        raise NotImplementedError


class TemplateRepositoryInterface(ABC):
    """
    Interface untuk template storage dan retrieval.
    """
    
    @abstractmethod
    async def get_by_id(self, template_id: str) -> Optional[Template]:
        """Get template by ID."""
        raise NotImplementedError
    
    @abstractmethod
    async def list_by_tone(self, tone: ToneType) -> List[Template]:
        """List templates filtered by tone."""
        raise NotImplementedError
    
    @abstractmethod
    async def list_by_language(self, language: Language) -> List[Template]:
        """List templates filtered by language."""
        raise NotImplementedError
    
    @abstractmethod
    async def list_all(self, active_only: bool = True) -> List[Template]:
        """List all templates."""
        raise NotImplementedError

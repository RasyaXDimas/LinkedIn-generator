"""
Dependency Injection Container.

Mengimplementasikan Dependency Injection pattern untuk:
1. Loose coupling antara layers
2. Easy testing dengan mock implementations
3. Centralized dependency management
"""

from typing import Optional, Type

from .config import Settings, get_settings
from .domain.interfaces import AIProviderInterface
from .infrastructure.logging_config import get_logger


logger = get_logger(__name__)


class Container:
    """
    Dependency Injection Container.
    
    Usage:
        # In application startup
        container = Container()
        container.wire()
        
        # Get dependencies
        ai_provider = container.get_ai_provider()
    
    Testing:
        # Mock dependencies
        container = Container(testing=True)
        container.register_ai_provider(MockAIProvider)
    """
    
    def __init__(self, testing: bool = False):
        """
        Initialize container.
        
        Args:
            testing: Set True untuk menggunakan test doubles
        """
        self._testing = testing
        self._settings: Optional[Settings] = None
        self._ai_provider: Optional[AIProviderInterface] = None
        self._ai_provider_class: Optional[Type[AIProviderInterface]] = None
        
    def wire(self) -> None:
        """
        Wire up semua dependencies.
        
        Method ini harus dipanggil saat application startup
        untuk menginisialisasi semua dependencies.
        """
        logger.info(
            "wiring_container",
            testing=self._testing,
            environment=self.settings.app_environment
        )
        
        # Initialize AI provider
        _ = self.ai_provider
        
        logger.info("container_wired_successfully")
    
    @property
    def settings(self) -> Settings:
        """Get settings instance (lazy loading)."""
        if self._settings is None:
            self._settings = get_settings()
        return self._settings
    
    @property
    def ai_provider(self) -> AIProviderInterface:
        """
        Get AI provider instance (lazy loading dengan singleton pattern).
        
        Returns:
            AIProviderInterface implementation
        """
        if self._ai_provider is None:
            self._ai_provider = self._create_ai_provider()
        return self._ai_provider
    
    def _create_ai_provider(self) -> AIProviderInterface:
        """
        Factory method untuk membuat AI provider instance.
        
        Returns:
            AIProviderInterface implementation
        """
        if self._ai_provider_class:
            # Use registered class (untuk testing)
            return self._ai_provider_class()
        
        # Import di sini untuk avoid circular imports
        from .infrastructure.ai_provider import OpenCodeGoProvider
        
        return OpenCodeGoProvider(
            api_key=self.settings.opencode_api_key,
            base_url=self.settings.opencode_base_url,
            model=self.settings.opencode_model,
            timeout=self.settings.opencode_timeout,
            max_retries=self.settings.opencode_max_retries
        )
    
    def register_ai_provider(
        self, 
        provider_class: Type[AIProviderInterface]
    ) -> None:
        """
        Register custom AI provider class (untuk testing).
        
        Args:
            provider_class: Class yang mengimplementasikan AIProviderInterface
        """
        self._ai_provider_class = provider_class
        self._ai_provider = None  # Reset untuk force re-creation
        logger.info(
            "registered_ai_provider",
            provider_class=provider_class.__name__
        )
    
    def reset(self) -> None:
        """Reset semua cached dependencies (untuk testing)."""
        self._ai_provider = None
        self._ai_provider_class = None
        logger.debug("container_reset")


# Global container instance
_container: Optional[Container] = None


def get_container(testing: bool = False) -> Container:
    """
    Get global container instance (singleton pattern).
    
    Args:
        testing: Set True untuk testing mode
        
    Returns:
        Container instance
    """
    global _container
    
    if _container is None:
        _container = Container(testing=testing)
        _container.wire()
    
    return _container


def reset_container() -> None:
    """Reset global container (untuk testing)."""
    global _container
    if _container:
        _container.reset()
    _container = None
    logger.debug("global_container_reset")

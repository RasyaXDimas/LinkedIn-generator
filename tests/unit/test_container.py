"""
Unit tests untuk Dependency Injection Container.
"""

import pytest

from linkedin_generator.container import Container, get_container, reset_container


class TestContainer:
    """Test suite untuk Container."""
    
    def test_container_initialization(self):
        """Test container initialization."""
        container = Container()
        
        assert container._testing is False
        assert container._ai_provider is None
    
    def test_container_testing_mode(self):
        """Test container in testing mode."""
        container = Container(testing=True)
        
        assert container._testing is True
    
    def test_settings_lazy_loading(self):
        """Test settings lazy loading."""
        container = Container(testing=True)
        
        # First access should load settings
        settings1 = container.settings
        settings2 = container.settings
        
        # Should return same instance
        assert settings1 is settings2
    
    def test_reset_container(self):
        """Test reset container."""
        # Create container
        container = get_container(testing=True)
        original_container = container
        
        # Reset
        reset_container()
        
        # Get new container
        new_container = get_container(testing=True)
        
        # Should be different instances
        assert new_container is not original_container
        
        # Cleanup
        reset_container()


class TestMockProviderRegistration:
    """Test suite untuk mock provider registration."""
    
    def test_register_ai_provider(self):
        """Test registering custom AI provider."""
        from tests.conftest import MockAIProvider
        
        container = Container(testing=True)
        
        # Register mock provider
        container.register_ai_provider(MockAIProvider)
        
        # Should be able to create provider
        # Note: In real test, we'd need proper mocking of settings
        assert container._ai_provider_class == MockAIProvider

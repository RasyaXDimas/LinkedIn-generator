"""
Unit tests untuk application exceptions.
"""

import pytest

from linkedin_generator.application.exceptions import (
    ApplicationError,
    ConfigurationError,
    ContentGenerationError,
    NotFoundError,
    ProviderError,
    RateLimitError,
    ValidationError,
)


class TestApplicationError:
    """Test suite untuk ApplicationError."""
    
    def test_basic_exception(self):
        """Test basic exception creation."""
        exc = ApplicationError("Test error")
        
        assert exc.message == "Test error"
        assert exc.code == "APP_ERROR"
        assert exc.status_code == 500
        assert str(exc) == "Test error"
    
    def test_exception_with_details(self):
        """Test exception dengan details."""
        exc = ApplicationError(
            message="Test error",
            code="TEST_ERROR",
            details={"field": "value"},
            status_code=400
        )
        
        assert exc.code == "TEST_ERROR"
        assert exc.details == {"field": "value"}
        assert exc.status_code == 400
    
    def test_to_dict(self):
        """Test to_dict method."""
        exc = ApplicationError(
            message="Test error",
            code="TEST_ERROR",
            details={"key": "value"}
        )
        
        result = exc.to_dict()
        
        assert result == {
            "error": {
                "code": "TEST_ERROR",
                "message": "Test error",
                "details": {"key": "value"}
            }
        }


class TestContentGenerationError:
    """Test suite untuk ContentGenerationError."""
    
    def test_default_values(self):
        """Test default values."""
        exc = ContentGenerationError()
        
        assert exc.message == "Failed to generate content"
        assert exc.code == "CONTENT_GENERATION_ERROR"
        assert exc.status_code == 502
    
    def test_custom_message(self):
        """Test custom message."""
        exc = ContentGenerationError("Custom error message")
        
        assert exc.message == "Custom error message"


class TestValidationError:
    """Test suite untuk ValidationError."""
    
    def test_default_values(self):
        """Test default values."""
        exc = ValidationError()
        
        assert exc.message == "Validation failed"
        assert exc.code == "VALIDATION_ERROR"
        assert exc.status_code == 400
    
    def test_with_details(self):
        """Test dengan error details."""
        exc = ValidationError(
            message="Field validation failed",
            details={"errors": ["field1 is required"]}
        )
        
        result = exc.to_dict()
        assert result["error"]["details"]["errors"] == ["field1 is required"]


class TestRateLimitError:
    """Test suite untuk RateLimitError."""
    
    def test_default_values(self):
        """Test default values."""
        exc = RateLimitError()
        
        assert exc.message == "Rate limit exceeded"
        assert exc.code == "RATE_LIMIT_EXCEEDED"
        assert exc.status_code == 429
        assert exc.retry_after == 60
    
    def test_custom_retry_after(self):
        """Test custom retry_after."""
        exc = RateLimitError(retry_after=120)
        
        assert exc.retry_after == 120


class TestProviderError:
    """Test suite untuk ProviderError."""
    
    def test_default_values(self):
        """Test default values."""
        exc = ProviderError()
        
        assert exc.message == "AI provider error"
        assert exc.code == "PROVIDER_ERROR"
        assert exc.provider == "unknown"
        assert exc.status_code == 502
    
    def test_with_provider(self):
        """Test dengan provider name."""
        exc = ProviderError(
            message="OpenAI API error",
            provider="openai"
        )
        
        assert exc.provider == "openai"
        assert exc.details["provider"] == "openai"


class TestNotFoundError:
    """Test suite untuk NotFoundError."""
    
    def test_basic(self):
        """Test basic not found error."""
        exc = NotFoundError()
        
        assert "Resource not found" == exc.message
        assert exc.code == "NOT_FOUND"
        assert exc.status_code == 404
    
    def test_with_resource_and_id(self):
        """Test dengan resource dan identifier."""
        exc = NotFoundError(resource="Template", identifier="template-123")
        
        assert exc.message == "Template not found: template-123"
        assert exc.details["resource"] == "Template"
        assert exc.details["identifier"] == "template-123"
    
    def test_with_resource_only(self):
        """Test dengan resource only."""
        exc = NotFoundError(resource="User")
        
        assert exc.message == "User not found"


class TestConfigurationError:
    """Test suite untuk ConfigurationError."""
    
    def test_default_values(self):
        """Test default values."""
        exc = ConfigurationError()
        
        assert exc.message == "Configuration error"
        assert exc.code == "CONFIGURATION_ERROR"
        assert exc.status_code == 500

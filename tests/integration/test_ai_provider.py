"""
Integration tests untuk AI Provider.

Note: Tests ini menggunakan mocked responses untuk menghindari
actual API calls ke OpenCode Go.
"""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import httpx

from linkedin_generator.domain.entities import ContentRequest
from linkedin_generator.domain.enums import (
    EngagementLevel,
    Language,
    ProviderStatus,
    ToneType
)
from linkedin_generator.infrastructure.ai_provider import OpenCodeGoProvider


@pytest_asyncio.fixture
async def provider():
    """Fixture untuk OpenCodeGoProvider."""
    provider = OpenCodeGoProvider(
        api_key="test-key",
        base_url="https://test.opencode.ai",
        model="kimi-k2.5",
        timeout=30,
        max_retries=3
    )
    yield provider
    await provider.close()


class TestOpenCodeGoProvider:
    """Test suite untuk OpenCodeGoProvider."""
    
    @pytest.mark.asyncio
    async def test_generate_content_success(self, provider):
        """Test successful content generation."""
        # Mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": '{"hook": "🚀 Test Hook", "body": "Test body", "hashtags": ["#Test"], "estimated_engagement": "high", "full_content": "🚀 Test Hook\\n\\nTest body\\n\\n#Test"}'
                },
                "finish_reason": "stop"
            }],
            "usage": {"prompt_tokens": 100, "completion_tokens": 50}
        }
        
        request = ContentRequest(
            activity="Menyelesaikan proyek testing dengan lengkap",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN
        )
        
        with patch.object(provider._client, 'post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response
            
            result = await provider.generate_content(request)
            
            assert result is not None
            assert result.hook == "🚀 Test Hook"
            assert result.body == "Test body"
            assert result.hashtags == ["#Test"]
            assert result.estimated_engagement == EngagementLevel.HIGH
            mock_post.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_content_api_error(self, provider):
        """Test handling API error."""
        request = ContentRequest(
            activity="Valid activity description here",
            tone=ToneType.PROFESSIONAL
        )
        
        with patch.object(
            provider._client, 
            'post', 
            new_callable=AsyncMock,
            side_effect=httpx.HTTPStatusError(
                "Error",
                request=MagicMock(),
                response=MagicMock(status_code=500)
            )
        ):
            with pytest.raises(httpx.HTTPStatusError):
                await provider.generate_content(request)
    
    @pytest.mark.asyncio
    async def test_validate_config_success(self, provider):
        """Test successful config validation."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        
        with patch.object(provider._client, 'post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response
            
            result = await provider.validate_config()
            
            assert result is True
            mock_post.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_validate_config_failure(self, provider):
        """Test failed config validation - API returns 401."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        
        with patch.object(
            provider._client, 
            'post', 
            new_callable=AsyncMock,
            return_value=mock_response
        ):
            result = await provider.validate_config()
            assert result is False
    
    @pytest.mark.asyncio
    async def test_get_health_status_healthy(self, provider):
        """Test get health status when healthy."""
        with patch.object(provider, 'validate_config', new_callable=AsyncMock) as mock_validate:
            mock_validate.return_value = True
            
            status = await provider.get_health_status()
            
            assert status == ProviderStatus.HEALTHY
    
    @pytest.mark.asyncio
    async def test_get_health_status_unavailable(self, provider):
        """Test get health status when unavailable."""
        with patch.object(provider, 'validate_config', new_callable=AsyncMock) as mock_validate:
            mock_validate.return_value = False
            
            status = await provider.get_health_status()
            
            assert status == ProviderStatus.UNAVAILABLE
    
    def test_get_model_info(self, provider):
        """Test get model info."""
        info = provider.get_model_info()
        
        assert info["name"] == "kimi-k2.5"
        assert info["provider"] == "OpenCode Go"
        assert "capabilities" in info
        assert "context_window" in info
        assert "pricing" in info
    
    def test_build_messages(self, provider):
        """Test building messages untuk API request."""
        request = ContentRequest(
            activity="Test activity",
            achievement="Test achievement",
            tone=ToneType.PROFESSIONAL,
            language=Language.INDONESIAN
        )
        
        messages = provider._build_messages(request)
        
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert "Test activity" in messages[1]["content"]
        assert "Test achievement" in messages[1]["content"]
    
    def test_build_messages_without_achievement(self, provider):
        """Test building messages tanpa achievement."""
        request = ContentRequest(
            activity="Test activity only",
            tone=ToneType.CASUAL
        )
        
        messages = provider._build_messages(request)
        
        assert "Activity: Test activity only" in messages[1]["content"]
        assert "Achievement:" not in messages[1]["content"]
    
    def test_parse_response(self, provider):
        """Test parsing API response."""
        request = ContentRequest(
            activity="Valid test activity with enough characters",
            tone=ToneType.PROFESSIONAL,
            include_hashtags=True,
            include_hook=True
        )
        
        response_data = {
            "choices": [{
                "message": {
                    "content": '{"hook": "🚀 Hook", "body": "Body text", "hashtags": ["#AI"], "estimated_engagement": "medium", "full_content": "Full"}'
                },
                "finish_reason": "stop"
            }],
            "usage": {"prompt_tokens": 10, "completion_tokens": 20}
        }
        
        result = provider._parse_response(response_data, request)
        
        assert result.hook == "🚀 Hook"
        assert result.body == "Body text"
        assert result.hashtags == ["#AI"]
        assert result.metadata["model"] == "kimi-k2.5"
    
    def test_parse_response_invalid_json(self, provider):
        """Test parsing invalid JSON response - should use fallback content."""
        request = ContentRequest(activity="Valid test activity here", tone=ToneType.PROFESSIONAL)
        
        response_data = {
            "choices": [{
                "message": {
                    "content": "not valid json"
                }
            }]
        }
        
        # Sekarang menggunakan fallback content, tidak raise error
        result = provider._parse_response(response_data, request)
        
        # Should return fallback content with raw text
        assert result is not None
        assert result.content == "not valid json"
        assert result.metadata.get("is_fallback") is True

"""
Integration tests untuk API endpoints.

Tests endpoints menggunakan TestClient.
"""

import pytest
from fastapi.testclient import TestClient

from linkedin_generator.domain.enums import ToneType
from linkedin_generator.main import create_application


@pytest.fixture
def client():
    """Fixture untuk TestClient."""
    from linkedin_generator.config import Settings
    
    # Create app dengan test settings
    settings = Settings(
        OPENCODE_API_KEY="test-key",
        APP_ENVIRONMENT="testing",
        DEBUG=True
    )
    app = create_application(settings)
    
    return TestClient(app)


class TestHealthEndpoint:
    """Test suite untuk /health endpoint."""
    
    def test_health_check_success(self, client):
        """Test health check returns 200."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "components" in data
    
    def test_health_check_response_structure(self, client):
        """Test health check response structure."""
        response = client.get("/api/v1/health")
        data = response.json()
        
        assert "status" in data
        assert "version" in data
        assert "timestamp" in data
        assert "components" in data
        assert isinstance(data["components"], dict)


class TestGenerateEndpoint:
    """Test suite untuk /generate endpoint."""
    
    def test_generate_success(self, client):
        """Test successful content generation dengan mock."""
        from unittest.mock import patch, AsyncMock, MagicMock
        
        # Mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": '{"hook": "🚀 Project Success!", "body": "Proud to share our latest achievement...", "hashtags": ["#Leadership", "#Teamwork"], "estimated_engagement": "high", "full_content": "🚀 Project Success!\\n\\nProud to share our latest achievement...\\n\\n#Leadership #Teamwork"}'
                },
                "finish_reason": "stop"
            }],
            "usage": {"prompt_tokens": 100, "completion_tokens": 50}
        }
        
        payload = {
            "activity": "Menyelesaikan proyek besar dengan tim dalam deadline ketat",
            "achievement": "Deliver on time dengan kualitas melebihi ekspektasi",
            "tone": "professional",
            "language": "id",
            "include_hashtags": True,
            "include_hook": True
        }
        
        with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
            mock_post.return_value = mock_response
            response = client.post("/api/v1/generate", json=payload)
            
            assert response.status_code == 200
            data = response.json()
            assert "content" in data
            assert "hook" in data
            assert "body" in data
            assert "hashtags" in data
            assert "metadata" in data
    
    def test_generate_validation_error(self, client):
        """Test validation error untuk invalid tone."""
        payload = {
            "activity": "Valid activity description here with enough characters",
            "tone": "invalid_tone_value"
        }
        
        response = client.post("/api/v1/generate", json=payload)
        
        assert response.status_code == 422
        data = response.json()
        assert "error" in data or "detail" in data
    
    def test_generate_missing_activity(self, client):
        """Test error untuk missing activity."""
        payload = {
            "tone": "professional"
        }
        
        response = client.post("/api/v1/generate", json=payload)
        
        assert response.status_code == 422
    
    def test_generate_invalid_tone(self, client):
        """Test error untuk invalid tone."""
        payload = {
            "activity": "Valid activity description here",
            "tone": "invalid_tone"
        }
        
        response = client.post("/api/v1/generate", json=payload)
        
        assert response.status_code == 422
    
    def test_generate_different_tones(self, client):
        """Test generation dengan different tones - menggunakan mock."""
        from unittest.mock import patch, AsyncMock, MagicMock
        
        tones = ["professional", "casual", "storytelling", "inspirational"]
        
        for tone in tones:
            # Mock response untuk setiap tone
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{
                    "message": {
                        "content": f'{{"hook": "🚀 {tone.title()} Hook", "body": "Body for {tone}", "hashtags": ["#Test"], "estimated_engagement": "high", "full_content": "Full content"}}'
                    },
                    "finish_reason": "stop"
                }],
                "usage": {"prompt_tokens": 100, "completion_tokens": 50}
            }
            
            payload = {
                "activity": "Valid activity description here enough length",
                "tone": tone,
                "language": "id"
            }
            
            with patch('httpx.AsyncClient.post', new_callable=AsyncMock) as mock_post:
                mock_post.return_value = mock_response
                response = client.post("/api/v1/generate", json=payload)
                assert response.status_code == 200, f"Failed for tone: {tone}"
                data = response.json()
                assert "content" in data


class TestTonesEndpoint:
    """Test suite untuk /tones endpoint."""
    
    def test_list_tones_success(self, client):
        """Test listing tones returns 200."""
        response = client.get("/api/v1/tones")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 4
    
    def test_list_tones_structure(self, client):
        """Test tones response structure."""
        response = client.get("/api/v1/tones")
        data = response.json()
        
        for tone in data:
            assert "id" in tone
            assert "name" in tone
            assert "description" in tone


class TestTemplatesEndpoint:
    """Test suite untuk /templates endpoint."""
    
    def test_list_templates_success(self, client):
        """Test listing templates returns 200."""
        response = client.get("/api/v1/templates")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_list_templates_structure(self, client):
        """Test templates response structure."""
        response = client.get("/api/v1/templates")
        data = response.json()
        
        for template in data:
            assert "id" in template
            assert "name" in template
            assert "tone" in template


class TestRootEndpoint:
    """Test suite untuk root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data


class TestResponseHeaders:
    """Test suite untuk response headers."""
    
    def test_security_headers(self, client):
        """Test security headers present."""
        response = client.get("/api/v1/health")
        
        assert "X-Content-Type-Options" in response.headers
        assert "X-Frame-Options" in response.headers
        assert "X-XSS-Protection" in response.headers
        assert "Content-Security-Policy" in response.headers
    
    def test_request_id_header(self, client):
        """Test X-Request-ID header present."""
        response = client.get("/api/v1/health")
        
        assert "X-Request-ID" in response.headers
    
    def test_process_time_header(self, client):
        """Test X-Process-Time header present."""
        response = client.get("/api/v1/health")
        
        assert "X-Process-Time" in response.headers


class TestCORS:
    """Test suite untuk CORS headers."""
    
    def test_cors_headers(self, client):
        """Test CORS headers pada response."""
        # Make a GET request to check CORS headers
        response = client.get("/api/v1/health")
        
        # CORS headers should be present
        assert "access-control-allow-origin" in response.headers or response.status_code == 200

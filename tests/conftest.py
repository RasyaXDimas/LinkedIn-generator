"""
Pytest fixtures dan configuration.

Fixtures yang tersedia:
    - settings: Test settings
    - mock_ai_provider: Mock AI provider untuk testing
    - sample_content_request: Sample request untuk testing
"""

import sys
from pathlib import Path

# Add project root to Python path untuk memastikan imports work
# Ini berguna ketika running tests tanpa package terinstall
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Add src to path jika belum ada
src_path = project_root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

import pytest
import pytest_asyncio

try:
    from linkedin_generator.config import Settings
except ImportError as e:
    raise ImportError(
        f"Cannot import linkedin_generator: {e}\n"
        "Pastikan:\n"
        "1. Virtual environment aktif (run: .\\venv-activate.ps1 atau source venv-activate.sh)\n"
        "2. Package terinstall (run: pip install -e .)\n"
        "3. Running test dari project root directory"
    )
from linkedin_generator.domain.entities import ContentRequest, GeneratedContent
from linkedin_generator.domain.enums import EngagementLevel, Language, ToneType
from linkedin_generator.domain.interfaces import AIProviderInterface


class MockAIProvider(AIProviderInterface):
    """Mock AI provider untuk testing tanpa actual API calls."""
    
    def __init__(self):
        self.call_count = 0
        self.last_request = None
    
    async def generate_content(self, request, system_prompt=None):
        self.call_count += 1
        self.last_request = request
        
        # Return mock response
        return GeneratedContent(
            content="Mock LinkedIn post content untuk testing.",
            hook="🚀 Mock Hook",
            body="Mock body content untuk testing purposes.",
            hashtags=["#Mock", "#Testing"],
            estimated_engagement=EngagementLevel.MEDIUM,
            character_count=100,
            metadata={"mock": True, "model": "mock-model"}
        )
    
    async def validate_config(self):
        return True
    
    async def get_health_status(self):
        from linkedin_generator.domain.enums import ProviderStatus
        return ProviderStatus.HEALTHY
    
    def get_model_info(self):
        return {"name": "mock-model", "provider": "mock"}


@pytest.fixture
def settings():
    """Test settings."""
    return Settings(
        OPENCODE_API_KEY="test-api-key",
        APP_ENVIRONMENT="testing",
        DEBUG=True
    )


@pytest.fixture
def mock_ai_provider():
    """Mock AI provider fixture."""
    return MockAIProvider()


@pytest.fixture
def sample_content_request():
    """Sample content request untuk testing."""
    return ContentRequest(
        activity="Menyelesaikan sertifikasi AWS Solutions Architect",
        achievement="Lulus dengan score 95%",
        tone=ToneType.PROFESSIONAL,
        language=Language.INDONESIAN,
        include_hashtags=True,
        include_hook=True
    )


@pytest.fixture
def sample_generated_content():
    """Sample generated content untuk testing."""
    return GeneratedContent(
        content="🚀 Milestone Achieved!\n\nLorem ipsum dolor sit amet.\n\n#Test #Example",
        hook="🚀 Milestone Achieved!",
        body="Lorem ipsum dolor sit amet.",
        hashtags=["#Test", "#Example"],
        estimated_engagement=EngagementLevel.HIGH,
        character_count=80,
        metadata={"test": True}
    )


@pytest_asyncio.fixture
async def async_mock_provider():
    """Async mock provider fixture."""
    provider = MockAIProvider()
    yield provider

"""
Configuration management menggunakan Pydantic Settings.

Konfigurasi di-load dari environment variables dengan fallback ke default values.
Semua secrets harus di-set via environment variables, tidak di-hardcode.
"""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings dengan validasi.
    
    Environment variables akan di-load dari .env file (untuk development)
    atau dari actual environment variables (untuk production).
    
    Required environment variables:
        - OPENCODE_API_KEY: API key untuk OpenCode Go
    
    Optional environment variables:
        - OPENCODE_BASE_URL: Base URL untuk OpenCode API
        - OPENCODE_MODEL: Model name (default: kimi-k2.5)
        - DEBUG: Enable debug mode (default: False)
        - LOG_LEVEL: Logging level (default: INFO)
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra env vars
    )
    
    # Application Info
    app_name: str = Field(default="LinkedIn Generator", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    app_environment: str = Field(default="development", alias="APP_ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")
    
    # Server Settings
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    workers: int = Field(default=1, alias="WORKERS")
    
    # OpenCode Go API Configuration
    opencode_api_key: str = Field(alias="OPENCODE_API_KEY")
    opencode_base_url: str = Field(
        default="https://opencode.ai/zen/go/v1",
        alias="OPENCODE_BASE_URL"
    )
    opencode_model: str = Field(default="kimi-k2.5", alias="OPENCODE_MODEL")
    opencode_timeout: int = Field(default=120, alias="OPENCODE_TIMEOUT")
    opencode_max_retries: int = Field(default=2, alias="OPENCODE_MAX_RETRIES")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=10, alias="RATE_LIMIT_REQUESTS")
    rate_limit_period: int = Field(default=60, alias="RATE_LIMIT_PERIOD")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")
    
    # Security
    allowed_origins: str = Field(
        default="http://localhost:3000,http://localhost:8000",
        alias="ALLOWED_ORIGINS"
    )
    
    @field_validator('app_environment')
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validasi environment value."""
        allowed = {'development', 'staging', 'production', 'testing'}
        if v.lower() not in allowed:
            raise ValueError(f"Environment must be one of: {allowed}")
        return v.lower()
    
    @field_validator('log_level')
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validasi log level."""
        allowed = {'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'}
        upper_v = v.upper()
        if upper_v not in allowed:
            raise ValueError(f"Log level must be one of: {allowed}")
        return upper_v
    
    @field_validator('allowed_origins')
    @classmethod
    def validate_origins(cls, v: str) -> str:
        """Validasi format allowed origins."""
        if not v:
            return "*"
        return v
    
    @property
    def cors_origins(self) -> List[str]:
        """Get CORS origins sebagai list."""
        if not self.allowed_origins or self.allowed_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    @property
    def is_production(self) -> bool:
        """Check apakah environment adalah production."""
        return self.app_environment == "production"
    
    @property
    def is_development(self) -> bool:
        """Check apakah environment adalah development."""
        return self.app_environment == "development"
    
    @property
    def is_testing(self) -> bool:
        """Check apakah environment adalah testing."""
        return self.app_environment == "testing"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Menggunakan lru_cache untuk menghindari reload settings
    pada setiap request (performance optimization).
    
    Returns:
        Settings instance
    """
    return Settings()


# Export untuk convenience
settings = get_settings()

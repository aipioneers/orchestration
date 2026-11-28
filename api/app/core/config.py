"""Application configuration with Pydantic Settings."""

import time
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Application
    app_name: str = "AI Agent Orchestration Platform"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql+asyncpg://localhost:5432/orchestration"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Security
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Keycloak
    keycloak_url: str = "http://localhost:8080"
    keycloak_realm: str = "orchestration"
    keycloak_client_id: str = "orchestration-api"
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/1"
    
    def current_timestamp(self) -> float:
        """Get current timestamp in seconds."""
        return time.time()


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()

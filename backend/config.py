"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Portfolio Risk & Compliance Monitor"
    debug: bool = True
    api_prefix: str = "/api/v1"

    redis_url: str = "redis://localhost:6379/0"
    use_redis: bool = False

    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_deployment: str = "gpt-4o"
    azure_openai_api_version: str = "2024-02-15-preview"

    alpha_vantage_api_key: str = ""
    news_api_key: str = ""

    agentops_api_key: str = ""
    applicationinsights_connection_string: str = ""

    max_position_pct: float = 25.0
    max_sector_pct: float = 40.0
    var_confidence: float = 0.95


@lru_cache
def get_settings() -> Settings:
    return Settings()

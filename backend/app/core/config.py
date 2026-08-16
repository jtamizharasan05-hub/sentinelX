"""
Centralized application configuration.
Loaded once at startup from environment variables / .env file.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "SentinelX"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = "sqlite:///./sentinelx.db"
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    OTX_API_KEY: str | None = None
    ABUSEIPDB_API_KEY: str | None = None
    URLHAUS_AUTH_KEY: str = ""

    # Timeouts kept short so one slow OSINT source never stalls a search
    ENRICHMENT_TIMEOUT_SECONDS: float = 6.0


@lru_cache
def get_settings() -> Settings:
    return Settings()

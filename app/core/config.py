"""Application configuration.
Values are read from environment variables, falling back to a local `.env`
file.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    database_url: str


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance."""
    return Settings()
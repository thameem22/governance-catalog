from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = Field(
        default="postgresql+asyncpg://catalog:catalog@localhost:5432/domain_catalog"
    )
    base_url: str = Field(default="http://localhost:8000")
    cors_origins: str = Field(default="http://localhost:3000,http://localhost:5173")
    access_request_expiry_days: int = Field(default=30)
    testing: bool = Field(default=False)
    enable_openapi: bool = Field(default=True)

    # Local/dev auth: requests run as this user when enabled.
    # Production: set false and pass X-User-Sub (or wire real IdP later).
    dev_auth_enabled: bool = Field(default=False)
    dev_auth_sub: str = Field(default="dev-user")
    dev_auth_name: str = Field(default="")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

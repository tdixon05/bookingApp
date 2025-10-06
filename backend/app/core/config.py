from __future__ import annotations

from functools import lru_cache
from typing import Any

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_nested_delimiter="__")

    app_env: str = "dev"
    app_name: str = "Serene Spa Booking API"
    api_v1_prefix: str = "/api/v1"

    database_url: str
    timezone: str = "America/New_York"

    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_access_ttl_minutes: int = 15
    jwt_refresh_ttl_days: int = 7

    rate_limit_per_minute: int = 5

    sendgrid_api_key: str
    email_from: str
    frontend_base_url: AnyHttpUrl | None = None

    reminder_offset_hours_1: int = 24
    reminder_offset_hours_2: int = 2

    class Config:
        frozen = True


@lru_cache
def get_settings(**kwargs: Any) -> Settings:
    return Settings(**kwargs)


settings = get_settings()

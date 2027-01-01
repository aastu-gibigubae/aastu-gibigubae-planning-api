from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str
    app_version: str
    environment: str
    debug: bool

    # Database
    database_url: str

    # SSO
    sso_base_url: str

    # Auth
    session_cookie_name: str
    session_expire_minutes: int
    session_cookie_secure: bool
    session_cookie_samesite: Literal["lax", "strict", "none"]

    # CORS
    web_origin: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

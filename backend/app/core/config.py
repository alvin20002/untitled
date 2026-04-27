from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(value: str | None, default: list[str]) -> list[str]:
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str
    environment: str
    debug: bool
    api_v1_prefix: str
    secret_key: str
    jwt_algorithm: str
    access_token_minutes: int
    database_url: str
    allowed_origins: list[str]
    auto_init_db: bool
    auto_seed_demo: bool
    cache_ttl_seconds: int


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_name=os.getenv("APP_NAME", "FlowForge"),
        environment=os.getenv("APP_ENV", "development"),
        debug=_parse_bool(os.getenv("APP_DEBUG"), default=True),
        api_v1_prefix=os.getenv("API_V1_PREFIX", "/api/v1"),
        secret_key=os.getenv("SECRET_KEY", "change-me-in-production-at-least-32-bytes"),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        access_token_minutes=int(os.getenv("ACCESS_TOKEN_MINUTES", "720")),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./flowforge.db"),
        allowed_origins=_parse_csv(
            os.getenv("CORS_ORIGINS"),
            ["http://localhost:8080", "http://127.0.0.1:8080"],
        ),
        auto_init_db=_parse_bool(os.getenv("AUTO_INIT_DB"), default=True),
        auto_seed_demo=_parse_bool(os.getenv("AUTO_SEED_DEMO"), default=True),
        cache_ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "30")),
    )


def is_sqlite_url(database_url: str) -> bool:
    return database_url.startswith("sqlite")

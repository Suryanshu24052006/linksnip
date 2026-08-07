"""Central configuration, read from environment variables.

Defaults are chosen so the app runs with zero setup (SQLite + in-process Redis
fallback). In production you set DATABASE_URL to Postgres and REDIS_URL to a
real Redis instance (see docker-compose.yml).
"""
import os


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./linksnip.db")
    REDIS_URL: str = os.getenv("REDIS_URL", "")  # empty -> in-process fallback

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "10080"))

    # base62 offset so the first short code isn't a single character.
    CODE_OFFSET: int = int(os.getenv("CODE_OFFSET", "1000000"))

    # Cache time-to-live for code -> URL lookups (seconds).
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))

    # Rate limit for POST /api/shorten: MAX requests per WINDOW seconds, per user.
    RATE_LIMIT_MAX: int = int(os.getenv("RATE_LIMIT_MAX", "20"))
    RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")


settings = Settings()

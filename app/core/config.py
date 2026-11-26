"""Application settings loaded from environment variables / .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # --- App ---
    PROJECT_NAME: str = "MindCare API"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # --- CORS (comma-separated string, split into list via property) ---
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8081"

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg://mindcare:mindcare@localhost:5432/mindcare"

    # --- JWT auth ---
    JWT_SECRET_KEY: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # --- AI ---
    LLM_PROVIDER: str = "gemini"  # gemini | openai | anthropic
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"  # free-tier friendly default

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS origins as a list, tolerant of comma-separated env strings."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
    )

    app_name: str = "Notely AI"

    cors_origins: list[str] = ["http://localhost:3000"]

    model_service_url: str = "http://127.0.0.1:8001"
    model_timeout_seconds: float= Field(default=30, gt=0)

    max_upload_size_mb: int = Field(default=10, gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
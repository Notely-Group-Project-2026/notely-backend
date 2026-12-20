from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # tolerate leftover variables, e.g. MODEL_SERVICE_URL
        protected_namespaces=(),  # allow the `model_` field prefix
    )

    app_name: str = "Notely AI"

    cors_origins: list[str] = ["http://localhost:3000"]

    model_checkpoint_path: Path = PROJECT_ROOT / "model" / "stage1_best.pt"

    max_upload_size_mb: int = Field(default=10, gt=0)
    # The model analyses only the first 1.5 s; longer recordings are truncated to that.
    max_audio_duration_seconds: float = Field(default=10, gt=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()

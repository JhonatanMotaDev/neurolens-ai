from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "NeuroLens API"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    debug: bool = False

    # Database — swap DATABASE_URL for PostgreSQL in production
    database_url: str = "sqlite+aiosqlite:///./data/neurolens.db"

    # Storage paths (mounted as volumes in Docker)
    storage_root: Path = Path("./storage")
    eeg_upload_dir: Path = Path("./storage/eeg")
    models_dir: Path = Path("./storage/models")

    # Allowed EEG formats
    allowed_eeg_extensions: set[str] = {".edf", ".set"}
    max_upload_size_mb: int = 500

    # ML defaults
    default_classifier: Literal["random_forest", "svm", "logistic"] = "random_forest"
    random_state: int = 42

    # Auth placeholder — wire JWT/OAuth when ready
    auth_enabled: bool = False
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    @field_validator("debug", mode="before")
    @classmethod
    def _parse_debug_flag(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "production", "prod", "false", "0", "off", "no"}:
                return False
            if normalized in {"debug", "development", "dev", "true", "1", "on", "yes"}:
                return True
        return value

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.eeg_upload_dir.mkdir(parents=True, exist_ok=True)
    settings.models_dir.mkdir(parents=True, exist_ok=True)
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    Path("./data").mkdir(parents=True, exist_ok=True)
    return settings

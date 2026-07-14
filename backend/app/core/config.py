from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Compute the absolute path to the project root's .env file,
# regardless of the current working directory the app is launched from.
# config.py is at: deepdocs/backend/app/core/config.py
# .env is at:       deepdocs/.env
_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """
    Centralized application settings, loaded from environment variables
    (via a .env file in development). Pydantic validates types and
    required fields automatically at startup.
    """

    gemini_api_key: str
    model_name: str = "gemini-2.5-flash"
    chroma_persist_dir: str = "chroma_data"
    uploads_dir: str = "uploads"

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
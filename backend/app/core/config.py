import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _resolve_settings_env_file(override: str | None) -> Path | tuple[Path, Path]:
    if not override:
        return (
        PROJECT_ROOT / ".env",
        PROJECT_ROOT / ".env.development",
        )

    configured_env_file = Path(override)
    if not configured_env_file.is_absolute():
        configured_env_file = PROJECT_ROOT / configured_env_file

    if not configured_env_file.is_file():
        raise FileNotFoundError(
            "SUPPORT_HUB_ENV_FILE must point to an existing environment file."
        )

    return configured_env_file


SETTINGS_ENV_FILE = _resolve_settings_env_file(
    os.environ.get("SUPPORT_HUB_ENV_FILE")
)


class Settings(BaseSettings):
    # Application
    app_name: str = "Employee Support Hub"
    app_env: str = "development"
    debug: bool = True
    cors_allowed_origins: list[str] = ["http://localhost:5173"]

    # Backend
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # Database
    database_url: str = (
        "postgresql+psycopg://support_user:change_me@localhost:5432/employee_support"
    )

    # Authentication
    jwt_secret_key: str = (
        "development-only-change-this-secret-before-deployment"
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = ""

    # AI Provider
    ai_provider: str = "gemini"
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"

    # Embeddings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # ChromaDB
    chroma_persist_directory: str = "./chroma_data"

    # RAG
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.55

    # Monitoring
    enable_ai_logging: bool = True

    model_config = SettingsConfigDict(
        env_file=SETTINGS_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        env_ignore_empty=True,
    )

def validate_production_authentication(config: Settings) -> None:
    if config.app_env.casefold() not in {"prod", "production"}:
        return

    if config.debug:
        raise ValueError("DEBUG must be disabled in production.")

    secret = config.jwt_secret_key.strip()
    if (
        len(secret) < 32
        or "development-only" in secret.casefold()
        or "replace_with" in secret.casefold()
    ):
        raise ValueError(
            "JWT_SECRET_KEY must be a unique secret of at least 32 characters in production."
        )


@lru_cache
def get_settings() -> Settings:
    config = Settings()
    validate_production_authentication(config)
    return config


settings = get_settings()

from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Process configuration loaded once from the environment."""

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().with_name(".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    app_name: str = "scrag"
    environment: str = "local"
    log_level: str = "INFO"
    qdrant_url: str = "http://localhost:6333"
    openrouter_api_key: str
    embedding_model: str
    search_k: int
    qdrant_collection_name: str = "CSRAG"

    chunk_size: int = 1000;
    chunk_overlap: int = 100;

    query_rewrite_model: str;
    decision_model: str;
    generator_model: str;

    tavily_api_key: str
    voyage_api_key : str;

    base_url: str;

    upload_dir: str = "/uploads"

    @field_validator("qdrant_url")
    @classmethod
    def qdrant_url_is_http(cls, value: str) -> str:
        if value.startswith("http://") or value.startswith("https://"):
            return value
        raise ValueError("qdrant_url must be an HTTP URL")

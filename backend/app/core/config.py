from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/doc_assistant", alias="DATABASE_URL"
    )
    pgvector_collection: str = Field(default="rag_chunks", alias="PGVECTOR_COLLECTION")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    embedding_model_name: str = Field(default="text-embedding-3-large", alias="EMBEDDING_MODEL_NAME")
    llm_model_name: str = Field(default="gpt-4o-mini", alias="LLM_MODEL_NAME")
    chunk_size: int = Field(default=800, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=200, alias="CHUNK_OVERLAP")
    rag_top_k: int = Field(default=5, alias="RAG_TOP_K")
    doc_storage_path: Path = Field(default=Path("/data/documents"), alias="DOC_STORAGE_PATH")
    parsed_storage_path: Path = Field(default=Path("/data/parsed"), alias="PARSED_STORAGE_PATH")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    backend_host: str = Field(default="0.0.0.0", alias="BACKEND_HOST")
    backend_port: int = Field(default=8000, alias="BACKEND_PORT")
    streamlit_backend_url: str = Field(default="http://localhost:8000", alias="STREAMLIT_BACKEND_URL")
    eval_dataset_path: Path = Field(default=Path("backend/app/eval/sample_eval_dataset.json"), alias="EVAL_DATASET_PATH")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    settings = Settings()
    settings.doc_storage_path.mkdir(parents=True, exist_ok=True)
    settings.parsed_storage_path.mkdir(parents=True, exist_ok=True)
    return settings

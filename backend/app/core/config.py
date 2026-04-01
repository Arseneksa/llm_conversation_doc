from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Offline Doc Chat V2"
    api_v1_prefix: str = "/api"
    ollama_base_url: str = "http://ollama:11434"
    qdrant_url: str = "http://qdrant:6333"
    database_url: str = "postgresql+psycopg://docchat:docchat@postgres:5432/docchat"
    redis_url: str = "redis://redis:6379/0"
    upload_dir: str = "/app/uploads"
    qdrant_collection: str = "document_chunks_v2"
    embedding_model: str = "nomic-embed-text"
    llm_model: str = "llama3.1:8b"
    max_file_size_mb: int = 75
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12
    cors_origins: str = "http://localhost:3000"
    chunk_size: int = 1400
    chunk_overlap: int = 220
    retrieval_k: int = 6
    summary_reduce_target_chars: int = 12000

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def normalize_cors_origins(cls, value: str) -> str:
        return value or "http://localhost:3000"


settings = Settings()

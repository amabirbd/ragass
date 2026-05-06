from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    DATABASE_URL: str

    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8080", "http://127.0.0.1:5173"]

    # Debug
    DEBUG: bool = True

    # Vector storage
    CHROMA_DB_DIR: str = str(BASE_DIR / "chroma_db")

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "llama3:latest"
    LLM_EMBEDDING_MODEL: str = "nomic-embed-text"

    class Config:
        env_file = ".env"

    def chroma_tenant_dir(self, tenant_id: str) -> str:
        path = Path(self.CHROMA_DB_DIR) / str(tenant_id)
        path.mkdir(parents=True, exist_ok=True)
        return str(path)


settings = Settings()
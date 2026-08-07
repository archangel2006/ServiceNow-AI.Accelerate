# app/config.py

from pathlib import Path
from pydantic_settings import BaseSettings


APP_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    # Database / Auth / API settings
    database_url: str = "sqlite:///./copilot.db"
    jwt_secret: str = "change-me"
    cors_origins: str = '["http://localhost:3000"]'

    # External APIs
    finnhub_api_key: str = ""
    fmp_api_key: str = ""
    anthropic_api_key: str = ""

    # RAG paths
    # backend/app/rag/documents
    documents_path: str = str(APP_DIR / "rag" / "documents")

    # backend/app/rag/index
    vector_store_path: str = str(APP_DIR / "rag" / "index")

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
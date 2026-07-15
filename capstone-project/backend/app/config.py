from pydantic_settings import BaseSettings

# config: central app settings loaded from environment -------------------

class Settings(BaseSettings):
    database_url: str = "sqlite:///./copilot.db"
    jwt_secret: str = "change-me"
    anthropic_api_key: str = ""
    alpha_vantage_api_key: str = ""
    finnhub_api_key: str = ""
    fmp_api_key: str = ""
    vector_store_path: str = "./data/faiss_index"
    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"

settings = Settings()
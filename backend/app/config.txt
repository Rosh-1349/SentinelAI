"""
SentinelAI - Central configuration
"""
import os
from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = BASE_DIR / "chroma_store"


class Settings(BaseSettings):
    APP_NAME: str = "SentinelAI"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/sentinelai.db")
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", str(CHROMA_DIR))
    CORS_ORIGINS: list = ["*"]
    ANOMALY_CONTAMINATION: float = 0.08
    RISK_CRITICAL_THRESHOLD: float = 80.0
    RISK_HIGH_THRESHOLD: float = 60.0
    RISK_MEDIUM_THRESHOLD: float = 35.0

    class Config:
        env_file = ".env"


settings = Settings()
DATA_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)
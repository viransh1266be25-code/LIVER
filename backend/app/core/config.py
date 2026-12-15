
"""
HepatoCare AI Backend - Configuration Settings
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    PROJECT_NAME: str = "HepatoCare AI"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "1.0.0-research"
    DEBUG: bool = False

    # Project Root Directory
    BASE_DIR: Path = Path(__file__).resolve().parents[3]

    # ML Model Artifact Paths
    MODEL_PATH: Path = BASE_DIR / "ml" / "models" / "hepato_care_model.joblib"
    SHAP_PATH: Path = BASE_DIR / "ml" / "models" / "shap_explainer.joblib"
    MODEL_CARD_PATH: Path = BASE_DIR / "ml" / "models" / "model_card.json"

    # Security and CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000"
    ]

    # Optional Generative AI API Keys
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Pydantic Settings Configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()

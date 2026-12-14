"""
HepatoCare AI Backend - Configuration Settings
"""

import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "HepatoCare AI"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "1.0.0-research"
    DEBUG: bool = True
    
    # Model Artifact Paths - Project Root
    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    MODEL_PATH: str = os.path.join(BASE_DIR, "ml", "models", "hepato_care_model.joblib")
    SHAP_PATH: str = os.path.join(BASE_DIR, "ml", "models", "shap_explainer.joblib")
    MODEL_CARD_PATH: str = os.path.join(BASE_DIR, "ml", "models", "model_card.json")

    # Security & CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000"
    ]

    # Optional Generative LLM Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

settings = Settings()

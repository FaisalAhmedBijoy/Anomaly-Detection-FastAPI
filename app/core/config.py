import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration."""
    
    # App
    APP_NAME: str = "AML Oversight System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./aml_oversight.db"
    )
    
    # Security
    API_KEY: str = os.getenv("API_KEY", "dev-key-change-in-production")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    ALGORITHM: str = "HS256"
    
    # ML
    ANOMALY_THRESHOLD: float = 0.6
    CONTAMINATION: float = 0.1  # Expected proportion of anomalies
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "app.log")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Smart Support Ticket Router"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    DATABASE_URL: str = "sqlite:///./data/tickets.db"
    LOG_FILE_PATH: str = "./logs/classification.log"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

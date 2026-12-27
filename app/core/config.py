from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    DATABASE_URL: str
    MIGRATION_DATABASE_URL: str | None = None
    TEST_DATABASE_URL: str | None = None

    model_config = SettingsConfigDict(
        env_file= BASE_DIR / ".env",    
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()   
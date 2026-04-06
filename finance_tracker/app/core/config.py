"""
config.py-Application settings loaded from environment variables.
Uses pydantic BaseSettings so values can come from .env file or real env.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Finance Tracker API"
    DEBUG: bool = True

    DATABASE_URL: str = "mysql+pymysql://root:Root%401234@localhost:3306/finance_db"

    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

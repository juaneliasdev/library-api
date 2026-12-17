"""Application settings, read from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Each field is filled from the environment variable of the same name (case-insensitive)."""

    db_url: str = "sqlite:///./library.db"


settings = Settings()
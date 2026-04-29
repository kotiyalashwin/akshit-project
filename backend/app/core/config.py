from functools import lru_cache
from typing import Annotated

from pydantic import BeforeValidator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_csv(v):
    if isinstance(v, str):
        return [s.strip() for s in v.split(",") if s.strip()]
    return v


CSVList = Annotated[list[str], NoDecode, BeforeValidator(_split_csv)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"

    database_url: str = "sqlite:///./data/jobify.db"

    cors_origins: CSVList = ["http://localhost:5173"]

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

"""Central application configuration, loaded from environment variables."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    # LLM
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    demo_mode: bool = True

    # Database
    database_url: str = "sqlite:///./resolvex.db"

    # Frontend
    frontend_url: str = "http://localhost:3000"

    # Freshworks (mock by default; real integration is a Track 1 stretch goal)
    mock_freshworks: bool = True
    freshworks_domain: str = ""
    freshworks_api_key: str = ""

    # ElevenLabs (optional, never required for core functionality)
    elevenlabs_api_key: str = ""

    @property
    def llm_available(self) -> bool:
        return bool(self.openai_api_key) and not self.demo_mode


@lru_cache
def get_settings() -> Settings:
    return Settings()

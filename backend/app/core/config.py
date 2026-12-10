"""Process-level settings from the environment.

Model names, chunk sizes and prompts are NOT here: they live in `rag_configs` rows
so every query can be traced to the exact config version it ran against.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://rag:rag@localhost:5432/rag"
    redis_url: str = "redis://localhost:6379/0"

    # Dev-only fallbacks; set real values in .env
    api_key_pepper: str = "dev-only-pepper"
    jwt_secret: str = "dev-only-secret"

    llm_provider: str = "mistral"
    llm_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"

    embedding_provider: str = "hosted"
    embedding_api_key: str = ""

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    storage_dir: str = "./storage"


@lru_cache
def get_settings() -> Settings:
    return Settings()

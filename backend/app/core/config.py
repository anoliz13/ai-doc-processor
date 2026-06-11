import os
from typing import Literal
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "AI Document Processor"
    app_env: str = "development"
    app_secret_key: str = "change-this-to-a-random-secret-key"
    debug: bool = True

    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "ai_doc_processor"
    postgres_user: str = "ai_doc_user"
    postgres_password: str = "ai_doc_password"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    @property
    def database_url_sync(self) -> str:
        return f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    redis_host: str = "redis"
    redis_port: int = 6379

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/0"

    @property
    def celery_broker_url(self) -> str:
        return self.redis_url

    @property
    def celery_result_backend(self) -> str:
        return self.redis_url

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    ai_provider: Literal["openai", "anthropic"] = "anthropic"
    ai_model: str = "claude-3-opus-20240229"

    rate_limit_per_minute: int = 60

    upload_dir: str = "uploads"
    max_upload_size_mb: int = 25

    @property
    def allowed_extensions(self) -> list[str]:
        return [".pdf", ".docx", ".txt"]

    log_level: str = "INFO"
    log_format: str = "json"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "case_sensitive": False}


@lru_cache()
def get_settings() -> Settings:
    return Settings()

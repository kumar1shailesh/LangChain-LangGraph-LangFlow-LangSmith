from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_provider: Literal["anthropic", "openai"] = Field(default="anthropic")

    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-5"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    langchain_tracing_v2: bool = False
    langchain_api_key: str | None = None
    langchain_project: str = "support-agent"
    langchain_endpoint: str = "https://api.smith.langchain.com"

    max_resolution_attempts: int = 2
    frustration_threshold: float = 0.7
    kb_top_k: int = 4

    host: str = "127.0.0.1"
    port: int = 8000


settings = Settings()

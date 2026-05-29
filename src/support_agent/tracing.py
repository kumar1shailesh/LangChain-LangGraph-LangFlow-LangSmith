from __future__ import annotations

import os

from support_agent.config import settings


def configure_langsmith() -> bool:
    """Wire LangSmith env vars from settings. Returns True if tracing is on."""
    if not settings.langchain_tracing_v2 or not settings.langchain_api_key:
        return False

    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    os.environ["LANGCHAIN_ENDPOINT"] = settings.langchain_endpoint
    return True

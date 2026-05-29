from __future__ import annotations

from functools import lru_cache

from langchain_core.language_models import BaseChatModel

from support_agent.config import settings


@lru_cache(maxsize=4)
def get_chat_model(temperature: float = 0.2) -> BaseChatModel:
    """Return a chat model based on the configured provider.

    Cached so repeated calls in the graph reuse the same client.
    """
    provider = settings.llm_provider
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic")
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
            temperature=temperature,
            max_tokens=1024,
        )

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        return ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=temperature,
        )

    raise ValueError(f"Unknown LLM provider: {provider}")

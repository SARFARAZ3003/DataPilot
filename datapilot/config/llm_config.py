"""LLM Configurations."""

from langchain_openai import ChatOpenAI
from config.settings import settings


def get_llm(tier: str) -> ChatOpenAI:
    """
    Returns the appropriate ChatOpenAI instance based on the requested tier.
    Tiers can be "reasoning", "fast", or "creative".
    """
    if tier == "reasoning":
        return ChatOpenAI(
            model=settings.REASONING_MODEL,
            temperature=settings.REASONING_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY
        )
    elif tier == "creative":
        return ChatOpenAI(
            model=settings.CREATIVE_MODEL,
            temperature=settings.CREATIVE_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY
        )
    elif tier == "fast":
        return ChatOpenAI(
            model=settings.FAST_MODEL,
            temperature=settings.FAST_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY
        )
    else:
        # Default fallback
        return ChatOpenAI(
            model=settings.FAST_MODEL,
            temperature=settings.FAST_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY
        )

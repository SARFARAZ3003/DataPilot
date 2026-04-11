import os
from crewai import LLM
from config.settings import settings


def get_llm(tier: str) -> LLM:
    """
    Returns the appropriate LLM instance based on the requested tier.
    Tiers can be "reasoning", "fast", or "creative".
    """
    base_url = os.getenv("OPENAI_API_BASE")
    
    if tier == "reasoning":
        return LLM(
            model=settings.REASONING_MODEL,
            temperature=settings.REASONING_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY,
            base_url=base_url
        )
    elif tier == "creative":
        return LLM(
            model=settings.CREATIVE_MODEL,
            temperature=settings.CREATIVE_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY,
            base_url=base_url
        )
    elif tier == "fast":
        return LLM(
            model=settings.FAST_MODEL,
            temperature=settings.FAST_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY,
            base_url=base_url
        )
    else:
        # Default fallback
        return LLM(
            model=settings.FAST_MODEL,
            temperature=settings.FAST_TEMPERATURE,
            api_key=settings.OPENAI_API_KEY,
            base_url=base_url
        )

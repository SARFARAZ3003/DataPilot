"""Configuration module."""
import os
from crewai import LLM
from config.settings import settings

# Each tier maps to its configured model and temperature.
_TIERS = {
    "reasoning": (settings.REASONING_MODEL, settings.REASONING_TEMPERATURE),
    "creative": (settings.CREATIVE_MODEL, settings.CREATIVE_TEMPERATURE),
    "fast": (settings.FAST_MODEL, settings.FAST_TEMPERATURE),
}


def _credentials(model: str) -> dict:
    """
    Picks the API key and base URL matching the model's provider prefix.
    Ollama runs locally and needs no key.
    """
    if model.startswith("gemini/"):
        return {"api_key": settings.GEMINI_API_KEY}
    if model.startswith("ollama/"):
        return {"base_url": settings.OLLAMA_API_BASE}
    return {
        "api_key": settings.OPENAI_API_KEY,
        "base_url": os.getenv("OPENAI_API_BASE"),
    }


def get_llm(tier: str) -> LLM:
    """
    Returns the appropriate LLM instance based on the requested tier.
    Tiers can be "reasoning", "fast", or "creative". Unknown tiers fall back to "fast".
    """
    model, temperature = _TIERS.get(tier, _TIERS["fast"])
    return LLM(model=model, temperature=temperature, **_credentials(model))

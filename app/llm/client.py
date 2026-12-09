"""
LLM client factory for the Enterprise AI Operations Copilot.

Uses OpenRouter via langchain-openai to interact with any target AI model structure.
"""

from typing import Sequence

from langchain_openai import ChatOpenAI

from app.core.config import _get_setting, settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_llm() -> ChatOpenAI:
    """Return a configured OpenRouter LLM instance."""
    api_key = _get_setting("OPENROUTER_API_KEY", settings.openrouter_api_key)
    if not api_key:
        raise ConfigurationError(
            "OPENROUTER_API_KEY is not set. Add it in Streamlit Cloud Settings → Secrets "
            "or enter it in the sidebar."
        )
    llm_model = _get_setting("LLM_MODEL", settings.llm_model)
    logger.debug("Initialising LLM client | model=%s via OpenRouter", llm_model)
    return ChatOpenAI(
        model=llm_model,
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        max_tokens=1024,
    )


def get_llm_with_tools(tools: Sequence) -> ChatOpenAI:
    """Return the LLM with the given tools bound for function-calling."""
    llm = get_llm()
    if not tools:
        return llm
    logger.debug("Binding %d tools to LLM", len(tools))
    return llm.bind_tools(list(tools))

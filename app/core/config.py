"""
Typed application settings loaded from environment variables / .env file.
Import `settings` — do not instantiate Settings directly.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from app.core.exceptions import ConfigurationError

load_dotenv()

# Resolve project root as two levels above this file (app/core/config.py)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def _get_setting(key: str, default: str = "") -> str:
    """Read from environment variables first, falling back to Streamlit secrets."""
    value = os.getenv(key)
    if value and value.strip():
        return value.strip()
    try:
        import streamlit as st

        secrets = st.secrets
        # 1. Exact top-level match
        if key in secrets and str(secrets[key]).strip():
            return str(secrets[key]).strip()
        # 2. Case-insensitive top-level or nested section match
        key_lower = key.lower()
        for k, v in secrets.items():
            if str(k).strip().lower() == key_lower and not isinstance(v, dict):
                if str(v).strip():
                    return str(v).strip()
            elif isinstance(v, dict):
                for nk, nv in v.items():
                    if str(nk).strip().lower() == key_lower and str(nv).strip():
                        return str(nv).strip()
    except Exception:
        pass
    return default


@dataclass(frozen=True)
class Settings:
    # ── LLM ──────────────────────────────────────────────────────────────────
    openrouter_api_key: str = field(default_factory=lambda: _get_setting("OPENROUTER_API_KEY", ""))
    llm_model: str = field(
        default_factory=lambda: _get_setting("LLM_MODEL", "google/gemini-3.6-flash")
    )

    # ── Embeddings ────────────────────────────────────────────────────────────
    embedding_model: str = field(
        default_factory=lambda: os.getenv(
            "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
        )
    )

    # ── Knowledge base ────────────────────────────────────────────────────────
    documents_dir: Path = field(
        default_factory=lambda: Path(
            os.getenv("DOCUMENTS_DIR", str(_PROJECT_ROOT / "data" / "documents"))
        )
    )
    chroma_persist_dir: Path = field(
        default_factory=lambda: Path(
            os.getenv("CHROMA_PERSIST_DIR", str(_PROJECT_ROOT / "data" / "chroma"))
        )
    )
    chroma_collection_name: str = field(
        default_factory=lambda: os.getenv("CHROMA_COLLECTION", "enterprise_knowledge")
    )

    # ── RAG ───────────────────────────────────────────────────────────────────
    rag_top_k: int = field(default_factory=lambda: int(os.getenv("RAG_TOP_K", "4")))
    chunk_size: int = field(default_factory=lambda: int(os.getenv("CHUNK_SIZE", "500")))
    chunk_overlap: int = field(default_factory=lambda: int(os.getenv("CHUNK_OVERLAP", "100")))

    def validate(self) -> None:
        """Raise ConfigurationError if any required setting is missing."""
        if not self.openrouter_api_key:
            raise ConfigurationError(
                "OPENROUTER_API_KEY is not set. "
                "Get your key at https://openrouter.ai/keys "
                "and create a .env file with OPENROUTER_API_KEY=<your_key>."
            )


# Singleton — loaded once at import time (validated lazily on LLM use so UI never crashes on boot)
settings = Settings()

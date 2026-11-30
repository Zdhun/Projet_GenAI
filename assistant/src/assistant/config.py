"""Chemins et réglages partagés par tous les niveaux.

Tout passe par des variables d'environnement (fichier .env à la racine du dépôt)
pour qu'un même réglage serve à la démo et à l'évaluation.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# src/assistant/config.py -> parents[3] = racine du dépôt
REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CORPUS_DIR = DATA_DIR / "corpus"
INDEX_DIR = DATA_DIR / "index"

CORPUS_FILE = CORPUS_DIR / "fiches.jsonl"
CHUNKS_FILE = INDEX_DIR / "chunks.jsonl"

load_dotenv(REPO_ROOT / ".env")

PROVIDER_BASE_URLS = {
    "openai": None,  # URL par défaut du SDK
    "groq": "https://api.groq.com/openai/v1",
    "ollama": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
}

PROVIDER_KEY_VARS = {
    "openai": "OPENAI_API_KEY",
    "groq": "GROQ_API_KEY",
    "ollama": None,
}


def _optional_float(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    return float(value)


def _optional_int(value: str | None) -> int | None:
    if value is None or value.strip() == "":
        return None
    return int(value)


@dataclass(frozen=True)
class LLMSettings:
    provider: str
    model: str
    api_key: str | None
    base_url: str | None
    temperature: float | None
    seed: int | None

    @classmethod
    def from_env(cls) -> "LLMSettings":
        provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
        if provider not in PROVIDER_BASE_URLS:
            raise ValueError(
                f"LLM_PROVIDER inconnu : {provider!r} (attendu : {', '.join(PROVIDER_BASE_URLS)})"
            )
        key_var = PROVIDER_KEY_VARS[provider]
        api_key = os.getenv(key_var) if key_var else "ollama"
        return cls(
            provider=provider,
            model=os.getenv("LLM_MODEL", "gpt-6-luna"),
            api_key=api_key or None,
            base_url=PROVIDER_BASE_URLS[provider],
            temperature=_optional_float(os.getenv("LLM_TEMPERATURE", "0")),
            seed=_optional_int(os.getenv("LLM_SEED", "42")),
        )


@dataclass(frozen=True)
class RetrievalSettings:
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small")
    top_k: int = 5
    candidates: int = 30  # profondeur de chaque liste avant fusion
    rrf_k: int = 60
    max_chunk_words: int = 220

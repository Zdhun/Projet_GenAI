"""Client LLM unique (API « chat completions » compatible OpenAI).

Marche avec OpenAI, Groq et Ollama : seul le fichier .env change. Chaque appel renvoie
le texte, les tokens et la latence, pour l'évaluation (tokens et latence par demande).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Protocol

from .config import LLMSettings


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float


class ChatModel(Protocol):
    def chat(self, messages: list[dict]) -> LLMResult: ...


class OpenAICompatibleLLM:
    """Appelle /chat/completions. Retire temperature/seed si le modèle les refuse."""

    def __init__(self, settings: LLMSettings | None = None) -> None:
        from openai import OpenAI

        self.settings = settings or LLMSettings.from_env()
        if not self.settings.api_key:
            raise RuntimeError(
                f"Clé d'API absente pour le fournisseur {self.settings.provider!r} : "
                "renseigne-la dans le fichier .env à la racine du dépôt (voir .env.example)."
            )
        self.client = OpenAI(api_key=self.settings.api_key, base_url=self.settings.base_url)
        self._dropped: set[str] = set()

    def _params(self) -> dict:
        params: dict = {}
        if self.settings.temperature is not None and "temperature" not in self._dropped:
            params["temperature"] = self.settings.temperature
        if self.settings.seed is not None and "seed" not in self._dropped:
            params["seed"] = self.settings.seed
        return params

    def chat(self, messages: list[dict]) -> LLMResult:
        from openai import BadRequestError

        while True:
            params = self._params()
            start = time.perf_counter()
            try:
                response = self.client.chat.completions.create(
                    model=self.settings.model, messages=messages, **params
                )
                break
            except BadRequestError as err:
                # Certains modèles refusent temperature ou seed : on retire le paramètre fautif
                culprit = next((p for p in params if p in str(err)), None)
                if culprit is None:
                    raise
                self._dropped.add(culprit)
        latency_ms = (time.perf_counter() - start) * 1000
        usage = response.usage
        return LLMResult(
            text=(response.choices[0].message.content or "").strip(),
            model=response.model,
            prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
            latency_ms=latency_ms,
        )

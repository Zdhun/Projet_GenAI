"""Client LLM unique (API « chat completions » compatible OpenAI).

Marche avec OpenAI, Groq et Ollama : seul le fichier .env change. Chaque appel renvoie
le texte, les tokens et la latence, pour l'évaluation (tokens et latence par demande).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Protocol

from .config import LLMSettings


@dataclass(frozen=True)
class LLMResult:
    text: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    tool_calls: list[dict] = ()

class ChatModel(Protocol):
    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | dict[str, Any] | None = None,
    ) -> LLMResult:
        ...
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

    def _params(self) -> dict[str, Any]:
        params: dict[str, Any] = {}
        if self.settings.temperature is not None and "temperature" not in self._dropped:
            params["temperature"] = self.settings.temperature
        if self.settings.seed is not None and "seed" not in self._dropped:
            params["seed"] = self.settings.seed
        return params

    def chat(
        self,
        messages: list[dict[str, Any]],
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | dict[str, Any] | None = None,
    ) -> LLMResult:
        from openai import BadRequestError

        extra: dict[str, Any] = {}
        if max_tokens is not None:
            extra["max_tokens"] = max_tokens
        if tools:
            extra["tools"] = tools
            extra["tool_choice"] = tool_choice if tool_choice is not None else "auto"
            if "reasoning_effort" not in self._dropped:
                extra["reasoning_effort"] = "none"

        while True:
            params = {**self._params(), **extra}
            if temperature is not None and "temperature" not in self._dropped:
                params["temperature"] = temperature

            start = time.perf_counter()
            try:
                response = self.client.chat.completions.create(
                    model=self.settings.model,
                    messages=messages,
                    **params,
                )
                break
            except BadRequestError as err:
                err_str = str(err)
                culprit = next(
                    (p for p in ("temperature", "seed", "reasoning_effort") if p in err_str and p not in self._dropped),
                    None,
                )
                if culprit is None:
                    raise
                self._dropped.add(culprit)
                extra.pop(culprit, None)

        latency_ms = (time.perf_counter() - start) * 1000.0
        usage = response.usage
        msg = response.choices[0].message
        raw_calls = getattr(msg, "tool_calls", None) or []
        tool_calls = [
            {
                "id": tc.id,
                "type": getattr(tc, "type", "function"),
                "function": {
                    "name": tc.function.name,
                    "arguments": tc.function.arguments,
                },
            }
            for tc in raw_calls
        ]

        return LLMResult(
            text=(msg.content or "").strip(),
            model=getattr(response, "model", self.settings.model),
            prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
            latency_ms=latency_ms,
            tool_calls=tool_calls,
        )
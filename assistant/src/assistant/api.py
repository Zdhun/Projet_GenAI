"""API HTTP de l'assistant, appelée par le site (web/) via la route Next.js /api/assistant.

    python -m assistant serve        # http://127.0.0.1:8765

Le site et eval.py passent par les MÊMES objets Level0 / Level1 : ce que montre la démo
est exactement ce qui est mesuré.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MAX_HISTORY = 8  # messages précédents transmis au LLM


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    level: Literal[0, 1] = 1
    history: list[ChatMessage] = Field(default_factory=list)
    mode: Literal["bm25", "dense", "hybrid"] = "hybrid"
    k: int = Field(default=5, ge=1, le=10)


class _State:
    """Objets lourds créés une fois au démarrage (modèle d'embeddings, index BM25, client LLM)."""

    def __init__(self) -> None:
        from .llm import OpenAICompatibleLLM
        from .levels import Level0, Level1
        from .rag.retriever import Retriever

        self.llm = OpenAICompatibleLLM()
        self.retriever = Retriever.from_corpus()
        self.level0 = Level0(self.llm)
        self.level1 = Level1(self.llm, self.retriever)
        self.chunks = {c.id: c for c in self.retriever.chunks}

    def system(self, level: int, mode: str, k: int):
        if level == 0:
            return self.level0
        if mode == self.level1.mode and k == self.level1.k:
            return self.level1
        from .levels import Level1

        return Level1(self.llm, self.retriever, k=k, mode=mode)


state: _State | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global state
    state = _State()
    yield


def create_app(with_state: bool = True) -> FastAPI:
    app = FastAPI(title="Worthy – assistant", lifespan=lifespan if with_state else None)

    @app.get("/health")
    def health() -> dict:
        if state is None:
            raise HTTPException(503, "assistant non initialisé")
        s = state.llm.settings
        return {
            "status": "ok",
            "provider": s.provider,
            "model": s.model,
            "levels": [0, 1],
            "passages": len(state.retriever.chunks),
        }

    @app.post("/ask")
    def ask(req: AskRequest) -> dict:
        if state is None:
            raise HTTPException(503, "assistant non initialisé")
        history = [m.model_dump() for m in req.history][-MAX_HISTORY:]
        answer = state.system(req.level, req.mode, req.k).answer(req.question, history)
        data = answer.to_dict()
        # Pour l'affichage : extrait de chaque passage fourni au LLM
        for passage in data["retrieved"]:
            chunk = state.chunks.get(passage["id"])
            body = chunk.text.split("\n", 1)[-1] if chunk else ""
            passage["excerpt"] = body[:500] + ("…" if len(body) > 500 else "")
        return data

    return app


app = create_app()

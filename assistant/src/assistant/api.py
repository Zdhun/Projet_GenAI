"""API HTTP (FastAPI) exposant les niveaux 0 à 3 et la gestion d'ordre du Niveau 2."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import RetrievalSettings
from .levels import Level0, Level1, Level2, Level3
from .llm import OpenAICompatibleLLM
from .rag.retriever import Retriever


class OrderConfirmationPayload(BaseModel):
    symbole: str
    sens: Literal["achat", "vente", "buy", "sell"]
    quantite: float = Field(..., gt=0)
    enveloppe: Literal["PEA", "CTO"] = "CTO"


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    level: Literal[0, 1, 2, 3] = 1
    k: int = Field(default_factory=lambda: RetrievalSettings().top_k, ge=1, le=20)
    mode: Literal["bm25", "dense", "hybrid"] = "hybrid"
    history: list[dict[str, Any]] | None = None
    confirmed_order: OrderConfirmationPayload | None = None


class _AppState:
    def __init__(self) -> None:
        self.llm: OpenAICompatibleLLM | None = None
        self._retriever: Retriever | None = None
        self.portfolio_state: dict[str, Any] = {
            "liquidites_eur": 10000.0,
            "enveloppe_defaut": "CTO",
            "positions": {},
            "ordres": [],
        }

    @property
    def retriever(self) -> Retriever:
        if self._retriever is None:
            self._retriever = Retriever.from_corpus()
        return self._retriever

    @retriever.setter
    def retriever(self, value: Retriever) -> None:
        self._retriever = value

    @property
    def chunks(self) -> dict[str, Any]:
        return {c.id: c for c in self.retriever.chunks}

    def get_llm(self) -> OpenAICompatibleLLM:
        if self.llm is None:
            self.llm = OpenAICompatibleLLM()
        return self.llm

    def system(self, level: int, mode: str = "hybrid", k: int | None = None) -> Any:
        llm = self.llm if getattr(self, "llm", None) is not None else self.get_llm()
        top_k = k if k is not None else RetrievalSettings().top_k
        if level == 0:
            return Level0(llm)
        if level == 1:
            return Level1(llm, self.retriever, k=top_k, mode=mode)
        if level == 2:
            return Level2(llm, retriever=self.retriever, portfolio_state=self.portfolio_state)
        if level == 3:
            return Level3(llm, self.retriever, k=top_k, mode=mode)
        raise ValueError(f"Niveau non supporté : {level}")


state = _AppState()


def create_app(with_state: bool = True) -> FastAPI:
    application = FastAPI(title="Worthy Assistant API", version="0.3.0")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/health")
    def health() -> dict[str, Any]:
        chunks = getattr(state, "chunks", None)
        n_passages = len(chunks) if chunks is not None else 0
        portfolio = getattr(state, "portfolio_state", None)
        return {
            "status": "ok",
            "passages": n_passages,
            "levels": [0, 1, 2, 3],
            "portfolio": {
                "liquidites_eur": portfolio["liquidites_eur"] if portfolio else 10000.0,
                "nb_ordres": len(portfolio["ordres"]) if portfolio else 0,
            },
        }

    @application.post("/ask")
    def ask(req: AskRequest) -> dict[str, Any]:
        try:
            _ = state.llm if getattr(state, "llm", None) is not None else state.get_llm()
        except RuntimeError as err:
            raise HTTPException(status_code=500, detail=str(err)) from err

        try:
            executed_order: dict[str, Any] | None = None
            if req.level == 2 and req.confirmed_order is not None:
                from .tools import build_tools

                portfolio = getattr(state, "portfolio_state", None)
                tools, _ = build_tools(
                    retriever=state.retriever,
                    portfolio_state=portfolio,
                )
                order_tool = next((t for t in tools if t.name == "passer_ordre"), None)
                if order_tool is not None:
                    executed_order = order_tool.fn(
                        symbole=req.confirmed_order.symbole,
                        sens=req.confirmed_order.sens,
                        quantite=req.confirmed_order.quantite,
                        enveloppe=req.confirmed_order.enveloppe,
                        confirme=True,
                    )

            sys_inst = state.system(req.level, req.mode, req.k)
            ans = sys_inst.answer(req.question, history=req.history).to_dict()

            chunks = getattr(state, "chunks", {}) or {}
            for item in ans.get("retrieved", []):
                chunk = chunks.get(item.get("id"))
                if chunk is not None and "excerpt" not in item:
                    item["excerpt"] = chunk.text.split("\n", 1)[-1].strip()

            if executed_order is not None:
                ans["executed_order"] = executed_order
            return ans

        except RuntimeError as err:
            raise HTTPException(status_code=500, detail=str(err)) from err
        except Exception as err:
            raise HTTPException(status_code=502, detail=f"{type(err).__name__}: {err}") from err

    return application


app = create_app(with_state=True)
"""API HTTP (FastAPI) des niveaux 0 à 3, appelée par le site via son relais /api/assistant.

POST /ask : une question à un niveau. Au niveau 2, l'agent peut préparer un ordre (champ
`pending_order` de la réponse) mais jamais l'exécuter. L'exécution passe par une confirmation
de l'utilisateur :
- dans le site, le bouton « Confirmer l'ordre » enregistre l'ordre dans la base Supabase
  (le site envoie alors son portefeuille dans le champ `portfolio`, pour que l'agent le consulte) ;
- sans le site, le client renvoie l'ordre dans `confirmed_order` : il est exécuté sur le portefeuille
  fictif de l'API, sans appeler le LLM.

Pas de CORS : seul le serveur du site appelle cette API (en local).
"""

from __future__ import annotations

import copy
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .config import RetrievalSettings
from .levels import Level0, Level1, Level2, Level3
from .llm import OpenAICompatibleLLM
from .rag.retriever import Retriever
from .tools import executer_ordre, new_portfolio_state


class OrderConfirmationPayload(BaseModel):
    symbole: str
    sens: Literal["achat", "vente"]
    quantite: int = Field(..., ge=1)
    enveloppe: Literal["PEA", "CTO"] = "CTO"


MAX_HISTORY = 10  # messages précédents transmis au LLM


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)
    level: Literal[0, 1, 2, 3] = 1
    k: int = Field(default_factory=lambda: RetrievalSettings().top_k, ge=1, le=20)
    mode: Literal["bm25", "dense", "hybrid"] = "hybrid"
    history: list[HistoryMessage] = Field(default_factory=list)
    # Niveau 2 uniquement
    portfolio: dict[str, Any] | None = None           # portefeuille du site (lecture seule)
    confirmed_order: OrderConfirmationPayload | None = None  # ordre confirmé par l'utilisateur


class _AppState:
    def __init__(self) -> None:
        self.llm: OpenAICompatibleLLM | None = None
        self._retriever: Retriever | None = None
        self.portfolio_state: dict[str, Any] = new_portfolio_state()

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

    def system(self, level: int, mode: str = "hybrid", k: int | None = None,
               portfolio: dict | None = None) -> Any:
        llm = self.get_llm()
        top_k = k if k is not None else RetrievalSettings().top_k
        if level == 0:
            return Level0(llm)
        if level == 1:
            return Level1(llm, self.retriever, k=top_k, mode=mode)
        if level == 2:
            return Level2(llm, retriever=self.retriever,
                          portfolio_state=portfolio if portfolio is not None else self.portfolio_state)
        if level == 3:
            return Level3(llm, self.retriever, k=top_k, mode=mode)
        raise ValueError(f"Niveau non supporté : {level}")


state = _AppState()


def _portfolio_from_site(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Portefeuille envoyé par le site -> état lisible par les outils de l'agent (copie)."""
    portfolio = new_portfolio_state(snapshot.get("liquidites_eur"))
    for pos in snapshot.get("positions", []):
        key = f"{pos['enveloppe']}:{pos['symbole']}"
        portfolio["positions"][key] = {
            "symbole": pos["symbole"],
            "enveloppe": pos["enveloppe"],
            "quantite": pos["quantite"],
            "pru_eur": pos["pru_eur"],
        }
    portfolio["ordres"] = copy.deepcopy(snapshot.get("ordres", []))
    return portfolio


def _executed_answer(req: AskRequest, result: dict[str, Any]) -> dict[str, Any]:
    """Réponse sans LLM à une confirmation d'ordre."""
    if result["statut"] == "execute":
        o = result["ordre"]
        text = (f"Ordre exécuté : {o['sens']} de {o['quantite']} {o['symbole']} ({o['nom']}) sur le "
                f"{o['enveloppe']} à {o['cours_eur']} €, soit {o['montant_eur']} € (cours du {o['date_cours']}).")
    else:
        text = f"Ordre non exécuté : {result.get('erreur') or result.get('raison')}"
    return {
        "level": 2, "question": req.question, "text": text, "model": "", "abstained": False,
        "clarification": False, "citations": [], "invalid_citations": [], "retrieved": [],
        "prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0.0, "retrieval_ms": 0.0,
        "steps": [], "pending_order": None, "executed_order": result,
    }


def create_app(with_state: bool = True) -> FastAPI:
    application = FastAPI(title="Worthy Assistant API", version="0.3.0")

    @application.get("/health")
    def health() -> dict[str, Any]:
        try:
            settings = state.get_llm().settings
        except RuntimeError:  # clé d'API absente : le site affiche quand même l'état
            settings = None
        return {
            "status": "ok",
            "passages": len(state.chunks),
            "levels": [0, 1, 2, 3],
            "provider": getattr(settings, "provider", None),
            "model": getattr(settings, "model", None),
        }

    @application.post("/ask")
    def ask(req: AskRequest) -> dict[str, Any]:
        if req.level != 2 and (req.confirmed_order is not None or req.portfolio is not None):
            raise HTTPException(status_code=422, detail="Ordres et portefeuille : niveau 2 uniquement.")

        if req.confirmed_order is not None:
            c = req.confirmed_order
            result = executer_ordre(state.portfolio_state, c.symbole, c.sens, c.quantite, c.enveloppe)
            return _executed_answer(req, result)

        try:
            portfolio = _portfolio_from_site(req.portfolio) if req.portfolio is not None else None
        except (KeyError, TypeError, AttributeError) as err:
            raise HTTPException(status_code=422, detail=f"Portefeuille illisible : {err}") from err

        history = [m.model_dump() for m in req.history][-MAX_HISTORY:]
        try:
            system = state.system(req.level, req.mode, req.k, portfolio=portfolio)
            ans = system.answer(req.question, history=history).to_dict()
        except RuntimeError as err:
            raise HTTPException(status_code=500, detail=str(err)) from err
        except Exception as err:
            raise HTTPException(status_code=502, detail=f"{type(err).__name__}: {err}") from err

        chunks = state.chunks
        for item in ans.get("retrieved", []):
            chunk = chunks.get(item.get("id"))
            body = chunk.text.split("\n", 1)[-1].strip() if chunk is not None else ""
            item["excerpt"] = body[:500] + ("…" if len(body) > 500 else "")
        return ans

    return application


app = create_app(with_state=True)

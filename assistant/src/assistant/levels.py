"""Niveaux 0 et 1, derrière une même interface : `answer(question) -> Answer`.

Niveau 0 : le LLM seul, avec le prompt système commun, sans documents ni outils.
Niveau 1 : RAG. Recherche hybride (BM25 + embeddings, fusion RRF), passages numérotés
dans le message, citations [n], droit de répondre « Je ne sais pas ».
"""

from __future__ import annotations

import re
import time
from dataclasses import asdict, dataclass, field

from .llm import ChatModel
from .prompts import CLARIFY_PREFIX, level0_messages, level1_messages
from .rag.retriever import Hit, Retriever

_CITATION = re.compile(r"\[(\d+(?:\s*[,;]\s*\d+)*)\]")

# Abstention : la consigne demande « Je ne sais pas », mais le modèle reformule parfois
# (« Je ne peux pas prévoir… »). On reconnaît ces variantes en début de réponse uniquement.
_ABSTENTION = re.compile(
    r"^(je ne sais pas"
    r"|je ne peux pas (prévoir|prédire|savoir|répondre|vous dire|dire|garantir|connaître)"
    r"|je n'ai pas (cette |l'|d')information"
    r"|il (est|m'est) impossible de (prévoir|prédire|savoir|répondre)"
    r"|personne ne peut (prévoir|prédire|savoir))"
)


def is_abstention(text: str) -> bool:
    cleaned = text.lstrip(" *_#>«\"'").lower().replace("’", "'")
    return bool(_ABSTENTION.match(cleaned))


@dataclass
class Answer:
    level: int
    question: str
    text: str
    model: str
    abstained: bool
    clarification: bool
    citations: list[str] = field(default_factory=list)       # ids des passages cités
    invalid_citations: list[int] = field(default_factory=list)  # numéros hors liste
    retrieved: list[dict] = field(default_factory=list)       # passages fournis au LLM
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: float = 0.0          # temps total (recherche + LLM)
    retrieval_ms: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def _starts_with(text: str, prefix: str) -> bool:
    cleaned = text.lstrip(" *_#>«\"'").lower()
    return cleaned.startswith(prefix)


def parse_citations(text: str, hits: list[Hit]) -> tuple[list[str], list[int]]:
    """Associe les [n] du texte aux passages fournis. Ordre de première citation, sans doublon."""
    by_rank = {h.rank: h.chunk.id for h in hits}
    cited: list[str] = []
    invalid: list[int] = []
    for group in _CITATION.findall(text):
        for num in re.split(r"\s*[,;]\s*", group):
            n = int(num)
            if n in by_rank:
                if by_rank[n] not in cited:
                    cited.append(by_rank[n])
            elif n not in invalid:
                invalid.append(n)
    return cited, invalid


class Level0:
    level = 0

    def __init__(self, llm: ChatModel) -> None:
        self.llm = llm

    def answer(self, question: str, history: list[dict] | None = None) -> Answer:
        result = self.llm.chat(level0_messages(question, history))
        return Answer(
            level=0,
            question=question,
            text=result.text,
            model=result.model,
            abstained=is_abstention(result.text),
            clarification=_starts_with(result.text, CLARIFY_PREFIX),
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
            latency_ms=result.latency_ms,
        )


class Level1:
    level = 1

    def __init__(
        self, llm: ChatModel, retriever: Retriever, k: int = 5, mode: str = "hybrid"
    ) -> None:
        self.llm = llm
        self.retriever = retriever
        self.k = k
        self.mode = mode
        if mode in ("dense", "hybrid"):
            retriever.dense  # charge le modèle d'embeddings ici, pas dans la latence de la 1re question

    def answer(self, question: str, history: list[dict] | None = None) -> Answer:
        start = time.perf_counter()
        hits = self.retriever.search(question, k=self.k, mode=self.mode)
        retrieval_ms = (time.perf_counter() - start) * 1000
        result = self.llm.chat(level1_messages(question, hits, history))
        citations, invalid = parse_citations(result.text, hits)
        return Answer(
            level=1,
            question=question,
            text=result.text,
            model=result.model,
            abstained=is_abstention(result.text),
            clarification=_starts_with(result.text, CLARIFY_PREFIX),
            citations=citations,
            invalid_citations=invalid,
            retrieved=[
                {
                    "rank": h.rank,
                    "id": h.chunk.id,
                    "doc_id": h.chunk.doc_id,
                    "title": h.chunk.title,
                    "section": h.chunk.section,
                    "url": h.chunk.url,
                    "score": h.score,
                    "bm25_rank": h.bm25_rank,
                    "dense_rank": h.dense_rank,
                }
                for h in hits
            ],
            prompt_tokens=result.prompt_tokens,
            completion_tokens=result.completion_tokens,
            latency_ms=retrieval_ms + result.latency_ms,
            retrieval_ms=retrieval_ms,
        )

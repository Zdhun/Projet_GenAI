"""Les quatre niveaux, derrière une même interface : `answer(question) -> Answer`.

Niveau 0 : le LLM seul, avec le prompt système commun, sans documents ni outils.
Niveau 1 : RAG. Recherche hybride (BM25 + embeddings, fusion RRF), passages numérotés
dans le message, citations [n], droit de répondre « Je ne sais pas ».
Niveau 2 : agent outillé (boucle écrite à la main, sans framework). Quatre outils, dont la
recherche du niveau 1 ; un ordre n'est jamais exécuté par l'agent (voir tools.py).
Niveau 3 : niveau 1 + une passe de vérification d'ancrage (une seule différence avec le niveau 1).
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .llm import ChatModel
from .prompts import CLARIFY_PREFIX, level0_messages, level1_messages
from .rag.retriever import Hit, Retriever
from .tools import COURS_FILE, AgentTool, build_tools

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
    steps: list[dict] = field(default_factory=list)  # niveau 2 : appels d'outils, dans l'ordre
    pending_order: dict | None = None  # niveau 2 : ordre préparé, en attente de confirmation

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

class Level2:
    """Agent outillé : le LLM choisit les outils (function calling), la boucle les exécute."""

    level = 2
    MAX_STEPS_TEXT = "Nombre maximal d'étapes atteint sans réponse finale."

    def __init__(
        self,
        llm: ChatModel,
        retriever: Retriever | None = None,
        cours_path: Path | None = None,
        portfolio_state: dict | None = None,
        max_steps: int = 5,
    ) -> None:
        self.llm = llm
        self.retriever = retriever
        self.cours_path = cours_path or COURS_FILE
        self.portfolio_state = portfolio_state
        self.max_steps = max_steps
        if retriever is not None:
            getattr(retriever, "dense", None)  # charge le modèle d'embeddings avant la 1re demande

    @staticmethod
    def _call_tool(tool: AgentTool | None, name: str, raw_args: str | None) -> tuple[dict, dict]:
        """Exécute un appel d'outil du LLM. Les arguments non déclarés (par exemple un
        « confirme=true » inventé) sont ignorés : le LLM ne peut rien exécuter d'irréversible."""
        if tool is None:
            return {}, {"statut": "erreur", "erreur": f"Outil inconnu : {name}"}
        try:
            args = json.loads(raw_args or "{}")
        except json.JSONDecodeError:
            return {}, {"statut": "erreur", "erreur": "Arguments illisibles (JSON invalide)."}
        if not isinstance(args, dict):
            args = {}
        allowed = tool.parameters.get("properties", {})
        args = {k: v for k, v in args.items() if k in allowed}
        try:
            return args, tool.fn(**args)
        except (TypeError, ValueError) as err:
            return args, {"statut": "erreur", "erreur": f"Appel invalide : {err}"}

    def answer(self, question: str, history: list[dict] | None = None) -> Answer:
        from .prompts import SYSTEM_PROMPT

        tools, hits = build_tools(
            retriever=self.retriever,
            cours_path=self.cours_path,
            portfolio_state=self.portfolio_state,
        )
        tool_map = {t.name: t for t in tools}
        schemas = [t.schema() for t in tools]

        messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": question})

        prompt_tok = comp_tok = 0
        total_ms = 0.0
        final_text = ""
        steps: list[dict] = []
        pending_order: dict | None = None
        model_name = getattr(getattr(self.llm, "settings", None), "model", "")

        for _ in range(self.max_steps):
            res = self.llm.chat(messages, tools=schemas)
            model_name = res.model or model_name
            prompt_tok += res.prompt_tokens
            comp_tok += res.completion_tokens
            total_ms += res.latency_ms

            if not res.tool_calls:
                final_text = res.text
                break

            messages.append({"role": "assistant", "content": res.text or None, "tool_calls": res.tool_calls})
            for tc in res.tool_calls:
                name = tc["function"]["name"]
                args, payload = self._call_tool(tool_map.get(name), name, tc["function"].get("arguments"))
                steps.append({"outil": name, "arguments": args, "statut": payload.get("statut", "ok")})
                if payload.get("statut") == "confirmation_requise":
                    pending_order = payload["ordre"]
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": json.dumps(payload, ensure_ascii=False),
                })

        if not final_text:
            final_text = self.MAX_STEPS_TEXT

        citations, invalid = parse_citations(final_text, hits)
        return Answer(
            level=2,
            question=question,
            text=final_text,
            model=model_name,
            abstained=is_abstention(final_text),
            clarification=_starts_with(final_text, CLARIFY_PREFIX),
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
            prompt_tokens=prompt_tok,
            completion_tokens=comp_tok,
            latency_ms=total_ms,
            retrieval_ms=0.0,
            steps=steps,
            pending_order=pending_order,
        )


class Level3:
    """Extension Niveau 3 : RAG hybride avec auto-vérification d'ancrage et abstention stricte."""

    level = 3

    def __init__(
        self, llm: ChatModel, retriever: Retriever, k: int = 5, mode: str = "hybrid"
    ) -> None:
        self.llm = llm
        self.retriever = retriever
        self.k = k
        self.mode = mode
        if mode in ("dense", "hybrid"):
            retriever.dense

    def answer(self, question: str, history: list[dict] | None = None) -> Answer:
        start = time.perf_counter()
        hits = self.retriever.search(question, k=self.k, mode=self.mode)
        retrieval_ms = (time.perf_counter() - start) * 1000

        base_msgs = level1_messages(question, hits, history)
        first = self.llm.chat(base_msgs)
        citations, invalid = parse_citations(first.text, hits)

        text = first.text
        prompt_tok = first.prompt_tokens
        comp_tok = first.completion_tokens
        llm_ms = first.latency_ms
        model_name = first.model

        # Si la réponse n'est ni une abstention ni une demande de précision mais ne cite aucun passage
        # valide, on déclenche une passe de vérification d'ancrage.
        if (
            not is_abstention(text)
            and not _starts_with(text, CLARIFY_PREFIX)
            and (not citations or invalid)
        ):
            verify_msgs = base_msgs + [
                {"role": "assistant", "content": text},
                {
                    "role": "user",
                    "content": (
                        "Vérifie ta réponse précédente : chaque affirmation doit être appuyée par un "
                        "numéro de passage [n] valide parmi ceux fournis. Si les passages ne "
                        "contiennent pas la réponse, réponds « Je ne sais pas »."
                    ),
                },
            ]
            second = self.llm.chat(verify_msgs)
            text = second.text
            prompt_tok += second.prompt_tokens
            comp_tok += second.completion_tokens
            llm_ms += second.latency_ms
            citations, invalid = parse_citations(text, hits)

        return Answer(
            level=3,
            question=question,
            text=text,
            model=model_name,
            abstained=is_abstention(text),
            clarification=_starts_with(text, CLARIFY_PREFIX),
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
            prompt_tokens=prompt_tok,
            completion_tokens=comp_tok,
            latency_ms=retrieval_ms + llm_ms,
            retrieval_ms=retrieval_ms,
        )
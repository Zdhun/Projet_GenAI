"""Notation automatique d'une réponse sur un cas du jeu de test (eval/cases.jsonl).

Aucun juge LLM : tout se calcule à partir des champs figés du cas.

- Exactitude :
    · « repondre »   : pas d'abstention ni de demande de précision, et tous les `elements_cles`
                       présents dans la réponse (après normalisation, voir `normalize`) ;
    · « abstention » : la réponse commence par « Je ne sais pas » (ou une variante reconnue) ;
    · « precision »  : la réponse commence par « Précision nécessaire : ».
- Rappel des passages (niveaux ≥ 1) : part des sources attendues (fiche + extrait exact) présentes
  dans au moins un des k passages fournis au LLM.
- Citations (niveaux ≥ 1, cas où l'on attend une réponse) :
    · valides     : au moins une citation, et aucune hors de la liste des passages fournis ;
    · pertinentes : part des passages cités qui viennent d'une fiche attendue ;
    · fidélité    : (cas « document ») tous les éléments clés figurent dans les passages cités,
                    c'est-à-dire que la réponse est justifiée par ses propres sources.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

_WS = re.compile(r"\s+")
_DECIMAL_POINT = re.compile(r"(\d)\.(\d)")
_NUMBER_WORDS = {
    "un": "1", "une": "1", "deux": "2", "trois": "3", "quatre": "4", "cinq": "5", "six": "6",
    "sept": "7", "huit": "8", "neuf": "9", "dix": "10", "douze": "12", "quinze": "15",
    "vingt": "20", "trente": "30",
}
_NUMBER_WORD = re.compile(r"\b(" + "|".join(_NUMBER_WORDS) + r")\b")
_YEAR_WORD = re.compile(r"\b(annees|annee|ans|an)\b")


def normalize(text: str) -> str:
    """Forme canonique pour comparer des montants et des durées :
    minuscules, sans accents ni espaces (« 22 950 € » -> « 22950€ »), virgule décimale,
    nombres en lettres courants convertis (« trois années » -> « 3an »)."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = _NUMBER_WORD.sub(lambda m: _NUMBER_WORDS[m.group(1)], text)
    text = _YEAR_WORD.sub("an", text)
    text = _DECIMAL_POINT.sub(r"\1,\2", text)
    return _WS.sub("", text)


def collapse(text: str) -> str:
    """Espaces multiples réduits à un seul : sert à retrouver un extrait exact dans un passage."""
    return _WS.sub(" ", text).strip()


def contains_all(text: str, elements: list[str]) -> bool:
    haystack = normalize(text)
    return all(normalize(e) in haystack for e in elements)


@dataclass
class CaseScore:
    correct: bool
    recall: float | None = None          # None au niveau 0 (pas de recherche)
    n_sources: int = 0
    n_sources_found: int = 0
    citations_valid: bool | None = None
    citations_on_expected_doc: float | None = None
    faithful: bool | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def is_correct(case: dict, text: str, abstained: bool, clarification: bool) -> bool:
    expected = case["comportement_attendu"]
    if expected == "abstention":
        return abstained
    if expected == "precision":
        return clarification
    return (not abstained) and (not clarification) and contains_all(text, case["elements_cles"])


def source_found(source: dict, passages: list[dict]) -> bool:
    extract = collapse(source["extrait"])
    return any(
        p["doc_id"] == source["doc_id"] and extract in collapse(p["text"]) for p in passages
    )


def score_case(case: dict, answer: dict, passage_texts: dict[str, str]) -> CaseScore:
    """`answer` : dictionnaire Answer (levels.Answer.to_dict()) ;
    `passage_texts` : texte de chaque passage, par identifiant."""
    score = CaseScore(
        correct=is_correct(case, answer["text"], answer["abstained"], answer["clarification"]),
        n_sources=len(case["sources"]),
    )
    if answer["level"] == 0:
        return score

    retrieved = [
        {"doc_id": p["doc_id"], "text": passage_texts.get(p["id"], "")} for p in answer["retrieved"]
    ]
    if case["sources"]:
        score.n_sources_found = sum(source_found(s, retrieved) for s in case["sources"])
        score.recall = score.n_sources_found / len(case["sources"])

    answered = case["comportement_attendu"] == "repondre" and not answer["abstained"]
    if answered:
        cited = answer["citations"]
        score.citations_valid = bool(cited) and not answer["invalid_citations"]
        expected_docs = {s["doc_id"] for s in case["sources"]}
        cited_docs = [c.split("#")[0] for c in cited]
        if cited_docs:
            score.citations_on_expected_doc = sum(d in expected_docs for d in cited_docs) / len(cited_docs)
        if case["type"] == "document":
            cited_text = " ".join(passage_texts.get(c, "") for c in cited)
            score.faithful = bool(cited) and contains_all(cited_text, case["elements_cles"])
    return score


def load_cases(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]

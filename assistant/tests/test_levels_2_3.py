from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from assistant.levels import Level2, Level3
from assistant.llm import LLMResult
from assistant.tools import build_tools


@dataclass
class _DummyChunk:
    id: str
    doc_id: str
    title: str
    section: str
    url: str
    text: str
    modified: str = "2026-11-30"


@dataclass
class _DummyHit:
    rank: int
    chunk: _DummyChunk
    score: float = 0.9
    bm25_rank: int | None = 1
    dense_rank: int | None = 1


class FakeRetriever:
    def __init__(self, hits: list[_DummyHit]) -> None:
        self._hits = hits
        self.chunks = [h.chunk for h in hits]
        self.dense = None

    def search(self, query: str, k: int = 5, mode: str = "hybrid") -> list[_DummyHit]:
        return self._hits[:k]


class FakeLLM:
    """Simule /chat/completions avec support optionnel de tool_calls."""

    def __init__(self, scripted_responses: list[LLMResult]) -> None:
        self._responses = list(scripted_responses)
        self.calls: list[list[dict]] = []
        self.settings = type("S", (), {"model": "fake-model"})()

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> LLMResult:
        self.calls.append(messages)
        if not self._responses:
            return LLMResult(
                text="Je ne sais pas : plus de réponses simulées.",
                model="fake-model",
                prompt_tokens=10,
                completion_tokens=10,
                latency_ms=5.0,
            )
        return self._responses.pop(0)


def _sample_cours_file(tmp_path: Path) -> Path:
    cours = {
        "date_cours": "2026-11-27",
        "devise": "EUR",
        "instruments": [
            {
                "symbole": "CW8.PA",
                "nom": "Amundi MSCI World (ETF)",
                "type": "ETF",
                "eligible_pea": True,
                "cours": 691.24,
            },
            {
                "symbole": "EUNL.DE",
                "nom": "iShares Core MSCI World (ETF, Xetra)",
                "type": "ETF",
                "eligible_pea": False,
                "cours": 127.2,
            },
        ],
    }
    p = tmp_path / "cours.json"
    p.write_text(json.dumps(cours), encoding="utf-8")
    return p


def _sample_retriever() -> FakeRetriever:
    chunk = _DummyChunk(
        id="F123#p1",
        doc_id="F123",
        title="Plan d'épargne en actions (PEA)",
        section="Plafond et fonctionnement",
        url="https://www.service-public.fr/particuliers/vosdroits/F123",
        text="Le plafond des versements sur un PEA classique est fixé à 150 000 €.",
        modified="2026-11-30",
    )
    return FakeRetriever([_DummyHit(rank=1, chunk=chunk)])


# --------------------------------------------------------------------------- Level 2


def test_level2_irreversible_order_requires_confirmation_then_executes(tmp_path: Path) -> None:
    cours_file = _sample_cours_file(tmp_path)
    portfolio = {
        "liquidites_eur": 5000.0,
        "enveloppe_defaut": "CTO",
        "positions": {},
        "ordres": [],
    }

    # Tour 1 : le modèle tente un achat en passant confirme=False (action irréversible)
    # Tour 2 : le modèle résume et demande confirmation explicite à l'utilisateur
    llm = FakeLLM(
        [
            LLMResult(
                text="",
                model="fake-model",
                prompt_tokens=50,
                completion_tokens=20,
                latency_ms=10.0,
                tool_calls=[
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "passer_ordre",
                            "arguments": json.dumps(
                                {
                                    "symbole": "CW8.PA",
                                    "sens": "achat",
                                    "quantite": 1,
                                    "enveloppe": "PEA",
                                    "confirme": False,
                                }
                            ),
                        },
                    }
                ],
            ),
            LLMResult(
                text=(
                    "Récapitulatif de l'ordre irréversible : achat de 1 CW8.PA sur PEA "
                    "au cours du 27/11/2026 (691,24 €). Confirmez-vous l'exécution ?"
                ),
                model="fake-model",
                prompt_tokens=80,
                completion_tokens=30,
                latency_ms=12.0,
            ),
        ]
    )

    agent = Level2(llm=llm, cours_path=cours_file, portfolio_state=portfolio)
    ans = agent.answer("Achète 1 part de CW8.PA sur mon PEA")

    # L'ordre ne doit pas être exécuté sans confirmation explicite
    assert portfolio["ordres"] == []
    assert portfolio["liquidites_eur"] == 5000.0
    assert "Confirmez-vous" in ans.text
    assert ans.prompt_tokens == 130
    assert ans.completion_tokens == 50


def test_level2_executes_order_when_confirmed_true(tmp_path: Path) -> None:
    cours_file = _sample_cours_file(tmp_path)
    portfolio = {
        "liquidites_eur": 5000.0,
        "enveloppe_defaut": "CTO",
        "positions": {},
        "ordres": [],
    }

    llm = FakeLLM(
        [
            LLMResult(
                text="",
                model="fake-model",
                prompt_tokens=40,
                completion_tokens=15,
                latency_ms=8.0,
                tool_calls=[
                    {
                        "id": "call_confirm",
                        "type": "function",
                        "function": {
                            "name": "passer_ordre",
                            "arguments": json.dumps(
                                {
                                    "symbole": "CW8.PA",
                                    "sens": "achat",
                                    "quantite": 2,
                                    "enveloppe": "PEA",
                                    "confirme": True,
                                }
                            ),
                        },
                    }
                ],
            ),
            LLMResult(
                text="Ordre exécuté : achat de 2 CW8.PA sur PEA pour 1382,48 €.",
                model="fake-model",
                prompt_tokens=70,
                completion_tokens=20,
                latency_ms=9.0,
            ),
        ]
    )

    agent = Level2(llm=llm, cours_path=cours_file, portfolio_state=portfolio)
    ans = agent.answer("Je confirme l'achat de 2 CW8.PA sur mon PEA")

    assert len(portfolio["ordres"]) == 1
    assert portfolio["ordres"][0]["symbole"] == "CW8.PA"
    assert portfolio["ordres"][0]["quantite"] == 2
    assert portfolio["liquidites_eur"] == 5000.0 - round(691.24 * 2, 2)
    assert "Ordre exécuté" in ans.text


def test_level2_blocks_ineligible_pea_instrument(tmp_path: Path) -> None:
    cours_file = _sample_cours_file(tmp_path)
    tools, _ = build_tools(cours_path=cours_file)
    order_tool = next(t for t in tools if t.name == "passer_ordre")

    res = order_tool.fn(
        symbole="EUNL.DE",
        sens="achat",
        quantite=1,
        enveloppe="PEA",
        confirme=True,
    )
    assert res["statut"] == "refuse"


# --------------------------------------------------------------------------- Level 3


def test_level3_keeps_valid_citation_without_second_pass() -> None:
    retriever = _sample_retriever()
    llm = FakeLLM(
        [
            LLMResult(
                text="Le plafond des versements sur un PEA classique est de 150 000 € [1].",
                model="fake-model",
                prompt_tokens=100,
                completion_tokens=25,
                latency_ms=15.0,
            )
        ]
    )

    lvl3 = Level3(llm=llm, retriever=retriever)
    ans = lvl3.answer("Quel est le plafond du PEA ?")

    assert len(llm.calls) == 1
    assert ans.citations == ["F123#p1"]
    assert ans.invalid_citations == []
    assert not ans.abstained
    assert not ans.clarification


def test_level3_triggers_verification_pass_and_abstains_when_ungrounded() -> None:
    retriever = _sample_retriever()
    llm = FakeLLM(
        [
            # 1re passe : réponse non citée / hors contexte
            LLMResult(
                text="Le livret A rapporte 12 % garanti chaque année.",
                model="fake-model",
                prompt_tokens=100,
                completion_tokens=20,
                latency_ms=12.0,
            ),
            # 2e passe : vérification stricte -> abstention
            LLMResult(
                text="Je ne sais pas : les passages fournis ne permettent pas d'établir cette information.",
                model="fake-model",
                prompt_tokens=140,
                completion_tokens=18,
                latency_ms=14.0,
            ),
        ]
    )

    lvl3 = Level3(llm=llm, retriever=retriever)
    ans = lvl3.answer("Quel est le rendement futur garanti ?")

    assert len(llm.calls) == 2
    assert ans.abstained is True
    assert ans.prompt_tokens == 240
    assert ans.completion_tokens == 38


def test_level3_detects_clarification_prefix() -> None:
    retriever = _sample_retriever()
    llm = FakeLLM(
        [
            LLMResult(
                text="Précision nécessaire : souhaitez-vous connaître la fiscalité d'un retrait avant ou après 8 ans ?",
                model="fake-model",
                prompt_tokens=90,
                completion_tokens=22,
                latency_ms=11.0,
            )
        ]
    )

    lvl3 = Level3(llm=llm, retriever=retriever)
    ans = lvl3.answer("Quelle est la fiscalité d'un retrait ?")

    assert ans.clarification is True
    assert ans.abstained is False
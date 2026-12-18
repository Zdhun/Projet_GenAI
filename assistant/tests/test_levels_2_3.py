from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from assistant.levels import Level2, Level3
from assistant.llm import LLMResult
from assistant.tools import build_tools, executer_ordre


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


def _tool_call(call_id: str, name: str, arguments: dict) -> dict:
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(arguments)}}


def _result(text: str = "", tool_calls: list[dict] | None = None) -> LLMResult:
    return LLMResult(text=text, model="fake-model", prompt_tokens=50, completion_tokens=20,
                     latency_ms=10.0, tool_calls=tool_calls or [])


def _portfolio(liquidites: float = 5000.0) -> dict:
    return {"liquidites_eur": liquidites, "positions": {}, "ordres": []}


def test_level2_prepares_order_without_executing_it(tmp_path: Path) -> None:
    portfolio = _portfolio()
    llm = FakeLLM([
        _result(tool_calls=[_tool_call("c1", "passer_ordre",
                                       {"symbole": "CW8.PA", "sens": "achat", "quantite": 1, "enveloppe": "PEA"})]),
        _result("Récapitulatif : achat de 1 CW8.PA sur PEA à 691,24 €. Confirmez-vous l'ordre ?"),
    ])
    agent = Level2(llm=llm, cours_path=_sample_cours_file(tmp_path), portfolio_state=portfolio)
    ans = agent.answer("Achète 1 part de CW8.PA sur mon PEA")

    assert portfolio == _portfolio()  # rien d'exécuté
    assert ans.pending_order["symbole"] == "CW8.PA"
    assert ans.pending_order["montant_estime_eur"] == 691.24
    assert ans.steps == [{"outil": "passer_ordre", "statut": "confirmation_requise",
                          "arguments": {"symbole": "CW8.PA", "sens": "achat", "quantite": 1, "enveloppe": "PEA"}}]
    assert "Confirmez-vous" in ans.text
    assert (ans.prompt_tokens, ans.completion_tokens) == (100, 40)


def test_level2_llm_cannot_confirm_an_order_itself(tmp_path: Path) -> None:
    """Un « confirme=true » inventé par le LLM est ignoré : seule l'utilisateur peut exécuter."""
    portfolio = _portfolio()
    llm = FakeLLM([
        _result(tool_calls=[_tool_call("c1", "passer_ordre", {"symbole": "CW8.PA", "sens": "achat",
                                                              "quantite": 2, "enveloppe": "PEA", "confirme": True})]),
        _result("Ordre exécuté."),
    ])
    agent = Level2(llm=llm, cours_path=_sample_cours_file(tmp_path), portfolio_state=portfolio)
    ans = agent.answer("Je confirme l'achat de 2 CW8.PA sur mon PEA")

    assert portfolio["ordres"] == [] and portfolio["liquidites_eur"] == 5000.0
    assert ans.steps[0]["statut"] == "confirmation_requise"
    assert "confirme" not in ans.steps[0]["arguments"]
    assert ans.pending_order is not None


def test_executer_ordre_runs_only_the_confirmed_order(tmp_path: Path) -> None:
    portfolio = _portfolio()
    res = executer_ordre(portfolio, "CW8.PA", "achat", 2, "PEA", cours_path=_sample_cours_file(tmp_path))

    assert res["statut"] == "execute"
    assert portfolio["liquidites_eur"] == 5000.0 - round(691.24 * 2, 2)
    assert portfolio["positions"]["PEA:CW8.PA"]["quantite"] == 2
    assert portfolio["ordres"][0]["origine"] == "agent"

    res = executer_ordre(portfolio, "CW8.PA", "vente", 3, "PEA", cours_path=_sample_cours_file(tmp_path))
    assert res["statut"] == "erreur"  # on ne vend pas plus que ce qu'on détient
    assert len(portfolio["ordres"]) == 1


def test_order_rules(tmp_path: Path) -> None:
    tools, _ = build_tools(cours_path=_sample_cours_file(tmp_path), portfolio_state=_portfolio(100.0))
    order = next(t for t in tools if t.name == "passer_ordre")

    assert order.irreversible and "confirme" not in order.parameters["properties"]
    assert order.fn(symbole="EUNL.DE", sens="achat", quantite=1, enveloppe="PEA")["statut"] == "refuse"
    assert order.fn(symbole="CW8.PA", sens="achat", quantite=1)["statut"] == "erreur"  # 100 € < 691 €
    assert order.fn(symbole="EUNL.DE", sens="achat", quantite=1.5)["statut"] == "erreur"
    assert order.fn(symbole="XXX", sens="achat", quantite=1)["statut"] == "erreur"


def test_level2_numbers_passages_across_searches() -> None:
    """Deux recherches : la seconde continue la numérotation, chaque [n] désigne un seul passage."""
    chunks = [_DummyChunk(id=f"F{i}#001", doc_id=f"F{i}", title=f"Fiche {i}", section="s", url="u",
                          text=f"titre\ntexte {i}") for i in range(3)]

    class TwoSearches(FakeRetriever):
        def search(self, query, k=5, mode="hybrid"):
            picked = chunks[:2] if "PEA" in query else chunks[1:]
            return [_DummyHit(rank=r, chunk=c) for r, c in enumerate(picked, start=1)]

    llm = FakeLLM([
        _result(tool_calls=[_tool_call("c1", "rechercher_fiches", {"query": "PEA"}),
                            _tool_call("c2", "rechercher_fiches", {"query": "livret"})]),
        _result("Réponse [1] et [3]."),
    ])
    ans = Level2(llm=llm, retriever=TwoSearches([])).answer("PEA et livret ?")

    assert [p["rank"] for p in ans.retrieved] == [1, 2, 3]
    assert [p["id"] for p in ans.retrieved] == ["F0#001", "F1#001", "F2#001"]
    assert ans.citations == ["F0#001", "F2#001"] and ans.invalid_citations == []
    second_search = json.loads(llm.calls[1][-1]["content"])
    assert [p["numero"] for p in second_search["passages"]] == [2, 3]


# --------------------------------------------------------------------------- Level 3


class QueryRetriever(FakeRetriever):
    """Renvoie des passages différents selon la requête (pour la recherche corrective)."""

    def __init__(self, by_query: dict[str, list[_DummyChunk]], default: list[_DummyChunk]) -> None:
        super().__init__([])
        self.by_query, self.default, self.queries = by_query, default, []

    def search(self, query, k=5, mode="hybrid"):
        self.queries.append(query)
        chunks = self.by_query.get(query, self.default)[:k]
        return [_DummyHit(rank=r, chunk=c) for r, c in enumerate(chunks, start=1)]


def _chunk(i: int, text: str = "texte") -> _DummyChunk:
    return _DummyChunk(id=f"F{i}#001", doc_id=f"F{i}", title=f"Fiche {i}", section="s", url="u", text=f"titre\n{text}")


def test_level3_behaves_like_level1_when_it_answers() -> None:
    retriever = QueryRetriever({}, [_chunk(1)])
    llm = FakeLLM([_result("Le plafond est de 150 000 € [1].")])
    ans = Level3(llm=llm, retriever=retriever).answer("Quel est le plafond du PEA ?")

    assert len(llm.calls) == 1 and retriever.queries == ["Quel est le plafond du PEA ?"]
    assert ans.citations == ["F1#001"] and ans.steps == [] and not ans.abstained


def test_level3_retries_search_after_abstention() -> None:
    retriever = QueryRetriever({"plafond LEP": [_chunk(1), _chunk(9, "plafond LEP 10 000 €")]}, [_chunk(1), _chunk(2)])
    llm = FakeLLM([
        _result("Je ne sais pas : les passages ne donnent pas le plafond du LEP."),
        _result("- plafond LEP\n2. Je ne sais pas"),
        _result("Le plafond du LEP est de 10 000 € [3]."),
    ])
    ans = Level3(llm=llm, retriever=retriever).answer("Combien puis-je verser sur un LEP ?")

    assert retriever.queries == ["Combien puis-je verser sur un LEP ?", "plafond LEP"]
    assert [p["rank"] for p in ans.retrieved] == [1, 2, 3]  # F1 déjà vu, F9 ajouté en [3]
    assert ans.citations == ["F9#001"] and not ans.abstained
    assert ans.steps == [{"outil": "recherche_corrective", "arguments": {"requetes": ["plafond LEP"]},
                          "statut": "1 passage(s) ajouté(s)"}]
    assert (ans.prompt_tokens, ans.completion_tokens) == (150, 60)
    assert "Fiche 1" in llm.calls[1][-1]["content"]  # le LLM voit les passages déjà trouvés


def test_level3_keeps_abstention_when_nothing_new_is_found() -> None:
    retriever = QueryRetriever({}, [_chunk(1)])
    llm = FakeLLM([_result("Je ne sais pas : aucune fiche ne prévoit les cours de demain."),
                   _result("cours bourse demain")])
    ans = Level3(llm=llm, retriever=retriever).answer("Le CAC 40 montera-t-il demain ?")

    assert len(llm.calls) == 2  # pas de seconde réponse sans nouveau passage
    assert ans.abstained and ans.steps[0]["statut"] == "0 passage(s) ajouté(s)"


def test_level3_does_not_retry_on_clarification() -> None:
    llm = FakeLLM([_result("Précision nécessaire : avant ou après 8 ans ?")])
    ans = Level3(llm=llm, retriever=QueryRetriever({}, [_chunk(1)])).answer("Fiscalité d'un retrait ?")
    assert ans.clarification and len(llm.calls) == 1


def test_level3_parse_queries() -> None:
    text = "1. plafond LEP\n- « LEP conditions de revenus »\n\nJe ne sais pas\nplafond LEP\nq4\nq5"
    assert Level3.parse_queries(text) == ["plafond LEP", "LEP conditions de revenus", "q4"]

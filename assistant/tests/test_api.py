from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from assistant import api
from assistant.config import RetrievalSettings
from assistant.levels import Level0, Level1
from assistant.rag.chunking import chunk_fiche
from assistant.rag.retriever import Retriever
from test_levels import FICHES, FakeLLM


@pytest.fixture
def client(tmp_path, monkeypatch):
    llm = FakeLLM("Le plafond est de 150 000 € [1].")
    llm.settings = SimpleNamespace(provider="fake", model="fake-model")
    chunks = [c for f in FICHES for c in chunk_fiche(f)]
    retriever = Retriever(chunks, RetrievalSettings(), index_dir=tmp_path)
    level1 = Level1(llm, retriever, mode="bm25")
    fake = SimpleNamespace(
        llm=llm,
        retriever=retriever,
        chunks={c.id: c for c in chunks},
        system=lambda level, mode, k, portfolio=None: Level0(llm) if level == 0 else level1,
        get_llm=lambda: llm,
        portfolio_state={"liquidites_eur": 1000.0, "positions": {}, "ordres": []},
    )
    monkeypatch.setattr(api, "state", fake)
    return TestClient(api.create_app(with_state=False)), llm


def test_health(client):
    http, _ = client
    body = http.get("/health").json()
    assert body["status"] == "ok" and body["passages"] == 2


def test_ask_level1_returns_citations_and_excerpts(client):
    http, _ = client
    res = http.post("/ask", json={"question": "plafond du PEA", "level": 1, "mode": "bm25"})
    assert res.status_code == 200
    body = res.json()
    assert body["level"] == 1
    assert body["citations"] == ["F2#000"]
    assert body["retrieved"][0]["excerpt"] == "Le plafond du PEA est de 150 000 €."


def test_ask_level0_forwards_history(client):
    http, llm = client
    history = [
        {"role": "user", "content": "Où placer 10 000 € ?"},
        {"role": "assistant", "content": "Précision nécessaire : quel horizon ?"},
    ]
    res = http.post("/ask", json={"question": "Dix ans.", "level": 0, "history": history})
    assert res.status_code == 200
    sent = llm.calls[-1]
    assert sent[1:3] == history and sent[-1] == {"role": "user", "content": "Dix ans."}


def test_ask_rejects_bad_level_and_empty_question(client):
    http, _ = client
    assert http.post("/ask", json={"question": "x", "level": 99}).status_code == 422
    assert http.post("/ask", json={"question": "", "level": 1}).status_code == 422


def test_confirmed_order_is_executed_without_calling_the_llm(client):
    http, llm = client
    res = http.post("/ask", json={"question": "Je confirme.", "level": 2, "confirmed_order": {
        "symbole": "PUST.PA", "sens": "achat", "quantite": 2, "enveloppe": "PEA"}})
    body = res.json()
    assert res.status_code == 200
    assert body["executed_order"]["statut"] == "execute"
    assert body["text"].startswith("Ordre exécuté")
    assert api.state.portfolio_state["positions"]["PEA:PUST.PA"]["quantite"] == 2
    assert body["prompt_tokens"] == 0


def test_orders_and_portfolio_are_level2_only(client):
    http, _ = client
    order = {"symbole": "PUST.PA", "sens": "achat", "quantite": 1}
    assert http.post("/ask", json={"question": "x", "level": 1, "confirmed_order": order}).status_code == 422
    assert http.post("/ask", json={"question": "x", "level": 2, "confirmed_order": {**order, "quantite": 0}}).status_code == 422

import math

import pytest

from assistant.rag.bm25 import BM25
from assistant.rag.chunking import chunk_fiche
from assistant.rag.fusion import reciprocal_rank_fusion
from assistant.rag.text import tokenize


# --- Tokenisation -----------------------------------------------------------

def test_tokenize_lowercases_strips_accents_stopwords_and_plural():
    assert tokenize("Les Intérêts du Livret A") == ["interet", "livret", "a"]


def test_tokenize_keeps_numbers():
    assert tokenize("plafond de 150 000 €") == ["plafond", "150", "000"]


# --- BM25 -------------------------------------------------------------------

DOCS = [
    "le livret A est un placement réglementé",
    "le PEA permet d'investir en actions européennes",
    "l'assurance vie après huit ans bénéficie d'un abattement",
]


def test_bm25_ranks_matching_document_first():
    bm25 = BM25(DOCS)
    assert bm25.search("plafond du PEA", k=3)[0][0] == 1
    assert bm25.search("assurance vie abattement", k=3)[0][0] == 2


def test_bm25_no_match_returns_nothing():
    assert BM25(DOCS).search("cryptomonnaie", k=3) == []


def test_bm25_matches_formula_on_single_term():
    bm25 = BM25(DOCS, k1=1.5, b=0.75)
    # « pea » : présent une fois dans le document 1 (n=1, N=3)
    idf = math.log(1 + (3 - 1 + 0.5) / (1 + 0.5))
    dl = len(tokenize(DOCS[1]))
    avgdl = sum(len(tokenize(d)) for d in DOCS) / 3
    expected = idf * 1 * 2.5 / (1 + 1.5 * (1 - 0.75 + 0.75 * dl / avgdl))
    assert bm25.score("PEA")[1] == pytest.approx(expected)


def test_bm25_rare_term_weighs_more_than_common_term():
    docs = ["livret livret rare", "livret", "livret"]
    bm25 = BM25(docs)
    assert bm25.idf["rare"] > bm25.idf["livret"]


# --- RRF --------------------------------------------------------------------

def test_rrf_scores_and_order():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "d"]], k=60)
    scores = dict(fused)
    assert scores["a"] == pytest.approx(1 / 61 + 1 / 62)
    assert scores["d"] == pytest.approx(1 / 63)
    # a et b sont à égalité : l'ordre d'apparition départage (déterministe)
    assert [item for item, _ in fused] == ["a", "b", "c", "d"]


def test_rrf_item_in_both_lists_beats_item_in_one():
    fused = reciprocal_rank_fusion([["x", "y"], ["z", "y"]])
    assert fused[0][0] == "y"


# --- Découpage --------------------------------------------------------------

FICHE = {
    "id": "F1",
    "title": "Livret A",
    "url": "https://example/F1",
    "modified": "2026-01-01",
    "sections": [
        {"path": ["Introduction"], "text": "Court texte."},
        {"path": ["Taux", "Cas : Particulier"], "text": "\n".join(["mot " * 30] * 5)},
    ],
}


def test_chunk_ids_headers_and_size_limit():
    chunks = chunk_fiche(FICHE, max_words=70)
    assert [c.id for c in chunks] == ["F1#000", "F1#001", "F1#002", "F1#003"]
    assert chunks[0].text == "Livret A — Introduction\nCourt texte."
    assert chunks[1].section == "Taux > Cas : Particulier"
    for c in chunks:
        body = c.text.split("\n", 1)[1]
        assert len(body.split()) <= 70


def test_chunk_splits_overlong_line():
    fiche = dict(FICHE, sections=[{"path": ["Long"], "text": "x " * 150}])
    chunks = chunk_fiche(fiche, max_words=60)
    assert [len(c.text.split("\n", 1)[1].split()) for c in chunks] == [60, 60, 30]

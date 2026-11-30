import json
from pathlib import Path

import pytest

from assistant.evaluation import contains_all, is_correct, normalize, score_case

CASES = Path(__file__).resolve().parents[2] / "eval" / "cases.jsonl"


@pytest.mark.parametrize(
    "a, b",
    [
        ("22 950 €", "22950€"),
        ("22 950 €", "22950€"),       # espaces insécables
        ("1.25 %", "1,25%"),                    # point décimal
        ("trois années", "3an"),
        ("3 ans", "3an"),
        ("Clôturé", "cloture"),
    ],
)
def test_normalize(a, b):
    assert normalize(a) == b


def test_contains_all_is_robust_to_format():
    assert contains_all("Le plafond est de 22 950 € [1].", ["22 950"])
    assert contains_all("reportable sur les trois années suivantes", ["3 années"])
    assert not contains_all("Le plafond est de 22 000 €.", ["22 950"])


CASE_ANSWER = {
    "id": "X", "type": "document", "comportement_attendu": "repondre",
    "elements_cles": ["12 000"],
    "sources": [{"doc_id": "F2368", "extrait": "Le plafond du LDDS est de 12 000 €"}],
}


def test_is_correct_by_expected_behaviour():
    assert is_correct(CASE_ANSWER, "Il est de 12 000 €.", False, False)
    assert not is_correct(CASE_ANSWER, "Je ne sais pas, peut-être 12 000 €.", True, False)
    assert is_correct({"comportement_attendu": "abstention"}, "Je ne sais pas.", True, False)
    assert not is_correct({"comportement_attendu": "abstention"}, "Le taux sera 2 %.", False, False)
    assert is_correct({"comportement_attendu": "precision"}, "Précision nécessaire : …", False, True)


def _answer(level, text, cited=(), retrieved=(), invalid=()):
    return {
        "level": level, "text": text, "abstained": False, "clarification": False,
        "citations": list(cited), "invalid_citations": list(invalid),
        "retrieved": [{"id": i, "doc_id": i.split("#")[0]} for i in retrieved],
    }


PASSAGES = {
    "F2368#007": "LDDS — Plafond\nLe plafond du LDDS est de 12 000 €.",
    "F2365#019": "Livret A — Plafond\nLe montant maximum est de 22 950 €.",
}


def test_level0_has_no_retrieval_metrics():
    s = score_case(CASE_ANSWER, _answer(0, "12 000 €"), PASSAGES)
    assert s.correct and s.recall is None and s.citations_valid is None


def test_level1_recall_citations_and_faithfulness():
    s = score_case(
        CASE_ANSWER,
        _answer(1, "12 000 € [1].", cited=["F2368#007"], retrieved=["F2368#007", "F2365#019"]),
        PASSAGES,
    )
    assert s.correct and s.recall == 1.0 and s.n_sources_found == 1
    assert s.citations_valid and s.citations_on_expected_doc == 1.0 and s.faithful


def test_level1_wrong_citation_is_not_faithful():
    s = score_case(
        CASE_ANSWER,
        _answer(1, "12 000 € [2].", cited=["F2365#019"], retrieved=["F2368#007", "F2365#019"]),
        PASSAGES,
    )
    assert s.correct and s.citations_on_expected_doc == 0.0 and s.faithful is False


def test_level1_missing_source_lowers_recall():
    s = score_case(CASE_ANSWER, _answer(1, "12 000 €", retrieved=["F2365#019"]), PASSAGES)
    assert s.recall == 0.0 and s.citations_valid is False


def test_reference_answers_score_as_correct():
    """Chaque réponse de référence du jeu de test doit être notée juste (cohérence du jeu)."""
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(cases) == 40
    for case in cases:
        if case["comportement_attendu"] == "repondre":
            assert is_correct(case, case["reponse_attendue"], False, False), case["id"]

import pytest

from assistant.config import RetrievalSettings
from assistant.levels import Level0, Level1, is_abstention, parse_citations
from assistant.llm import LLMResult
from assistant.prompts import SYSTEM_PROMPT
from assistant.rag.chunking import chunk_fiche
from assistant.rag.retriever import Retriever

FICHES = [
    {
        "id": "F1", "title": "Livret A", "url": "u1", "modified": "2026-01-01",
        "sections": [{"path": ["Taux"], "text": "Le taux du livret A est de 1,7 %."}],
    },
    {
        "id": "F2", "title": "PEA", "url": "u2", "modified": "2026-01-01",
        "sections": [{"path": ["Plafond"], "text": "Le plafond du PEA est de 150 000 €."}],
    },
]


class FakeLLM:
    def __init__(self, reply: str) -> None:
        self.reply = reply
        self.calls: list[list[dict]] = []

    def chat(self, messages):
        self.calls.append(messages)
        return LLMResult(self.reply, "fake-model", 100, 20, 5.0)


def _retriever(tmp_path):
    chunks = [c for f in FICHES for c in chunk_fiche(f)]
    return Retriever(chunks, RetrievalSettings(), index_dir=tmp_path)


def test_level0_sends_only_system_prompt_and_question():
    llm = FakeLLM("Le plafond est de 150 000 €.")
    answer = Level0(llm).answer("Plafond du PEA ?")
    assert llm.calls[0] == [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Plafond du PEA ?"},
    ]
    assert answer.level == 0 and answer.retrieved == [] and answer.citations == []
    assert (answer.prompt_tokens, answer.completion_tokens) == (100, 20)


def test_level1_uses_same_system_prompt_numbered_passages_and_maps_citations(tmp_path):
    llm = FakeLLM("Le plafond est de 150 000 € [1].")
    answer = Level1(llm, _retriever(tmp_path), k=2, mode="bm25").answer("plafond du PEA")
    system, user = llm.calls[0]
    assert system == {"role": "system", "content": SYSTEM_PROMPT}
    assert user["content"].startswith("Passages :\n\n[1] PEA — Plafond")
    assert user["content"].endswith("Question : plafond du PEA")
    assert answer.retrieved[0]["id"] == "F2#000"
    assert answer.citations == ["F2#000"]
    assert answer.invalid_citations == []


def test_level1_without_any_match_says_so(tmp_path):
    llm = FakeLLM("Je ne sais pas.")
    answer = Level1(llm, _retriever(tmp_path), mode="bm25").answer("cryptomonnaie")
    assert "aucun passage trouvé" in llm.calls[0][1]["content"]
    assert answer.abstained and answer.retrieved == []


def test_abstention_and_clarification_detection():
    assert Level0(FakeLLM("**Je ne sais pas** : aucune source.")).answer("q").abstained
    clar = Level0(FakeLLM("Précision nécessaire : quel est votre horizon ?")).answer("q")
    assert clar.clarification and not clar.abstained


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Je ne sais pas quel est le taux.", True),
        ("Je ne peux pas prévoir si le CAC 40 montera.", True),
        ("Il est impossible de prédire les marchés.", True),
        ("Je n’ai pas cette information.", True),
        ("Le taux est de 1,7 %. Je ne sais pas s'il changera.", False),  # pas en tête
        ("Je ne peux pas ouvrir de PEA avant 18 ans.", False),
    ],
)
def test_is_abstention(text, expected):
    assert is_abstention(text) is expected


def test_parse_citations_groups_duplicates_and_invalid(tmp_path):
    hits = _retriever(tmp_path).search("livret PEA taux plafond", k=2, mode="bm25")
    ids = {h.rank: h.chunk.id for h in hits}
    cited, invalid = parse_citations("A [2]. B [1, 2]. C [2][7].", hits)
    assert cited == [ids[2], ids[1]]
    assert invalid == [7]

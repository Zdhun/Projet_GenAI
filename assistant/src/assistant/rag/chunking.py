"""Découpage des fiches en passages numérotables.

Chaque section (chapitre, sous-chapitre, cas) devient un ou plusieurs passages d'au plus
`max_words` mots. Chaque passage est préfixé par « titre de la fiche — chemin de la section »
pour rester compréhensible seul (et pour aider les deux recherches).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Chunk:
    id: str          # ex. "F2365#007"
    doc_id: str      # ex. "F2365"
    title: str       # titre de la fiche
    section: str     # chemin de la section, ex. "Quel est le taux ? > Cas : Personne physique"
    url: str
    modified: str
    text: str        # texte du passage, préfixe compris

    def to_dict(self) -> dict:
        return asdict(self)


def _split_lines(lines: list[str], max_words: int) -> list[list[str]]:
    """Regroupe des lignes en paquets d'au plus max_words mots (une ligne trop longue est coupée)."""
    pieces: list[list[str]] = []
    current: list[str] = []
    count = 0
    for line in lines:
        words = line.split()
        while len(words) > max_words:  # ligne plus longue qu'un passage entier
            if current:
                pieces.append(current)
                current, count = [], 0
            pieces.append([" ".join(words[:max_words])])
            words = words[max_words:]
        if not words:
            continue
        if count + len(words) > max_words and current:
            pieces.append(current)
            current, count = [], 0
        current.append(" ".join(words))
        count += len(words)
    if current:
        pieces.append(current)
    return pieces


def chunk_fiche(fiche: dict, max_words: int = 220) -> list[Chunk]:
    chunks: list[Chunk] = []
    for section in fiche["sections"]:
        path = " > ".join(section["path"])
        lines = [line for line in section["text"].split("\n") if line.strip()]
        for piece in _split_lines(lines, max_words):
            header = f"{fiche['title']} — {path}"
            chunks.append(
                Chunk(
                    id=f"{fiche['id']}#{len(chunks):03d}",
                    doc_id=fiche["id"],
                    title=fiche["title"],
                    section=path,
                    url=fiche["url"],
                    modified=fiche["modified"],
                    text=header + "\n" + "\n".join(piece),
                )
            )
    return chunks


def chunk_corpus(fiches: list[dict], max_words: int = 220) -> list[Chunk]:
    return [chunk for fiche in fiches for chunk in chunk_fiche(fiche, max_words)]

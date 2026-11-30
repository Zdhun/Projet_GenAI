"""Normalisation et découpage en mots pour la recherche lexicale (BM25)."""

from __future__ import annotations

import re
import unicodedata

# Mots-outils français fréquents (liste courte et volontaire : on garde les négations,
# et « a » reste un mot à part entière pour ne pas perdre le « Livret A »)
STOPWORDS = set(
    """
    au aux avec ce ces cet cette d dans de des du elle en et eux il ils je l la le les leur
    leurs lui m ma mais me meme mes moi mon n nos notre nous on ou par pour qu que qui s sa se
    ses son sur t ta te tes toi ton tu un une vos votre vous y est sont etre ete avoir ai as
    avez ont c ca cela ci comme quel quelle quels quelles dont si plus ou donc car
    """.split()
)

_TOKEN = re.compile(r"[a-z0-9]+")


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )


def light_stem(token: str) -> str:
    """Racinisation minimale : retire le pluriel (« livrets » -> « livret »)."""
    if len(token) > 3 and token[-1] in "sx" and not token.isdigit():
        return token[:-1]
    return token


def tokenize(text: str) -> list[str]:
    text = strip_accents(text.lower())
    return [
        light_stem(tok)
        for tok in _TOKEN.findall(text)
        if tok not in STOPWORDS
    ]

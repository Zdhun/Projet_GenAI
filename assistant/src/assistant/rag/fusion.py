"""Reciprocal Rank Fusion (Cormack et al., 2009), écrite sans bibliothèque.

score(d) = somme sur chaque liste L contenant d de 1 / (k + rang_L(d)), rang commençant à 1.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Hashable, Sequence


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[Hashable]],
    k: int = 60,
) -> list[tuple[Hashable, float]]:
    scores: dict[Hashable, float] = defaultdict(float)
    first_seen: dict[Hashable, int] = {}
    order = 0
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] += 1.0 / (k + rank)
            if item not in first_seen:
                first_seen[item] = order
                order += 1
    # Égalité : on garde l'ordre d'apparition pour un résultat déterministe
    return sorted(scores.items(), key=lambda pair: (-pair[1], first_seen[pair[0]]))

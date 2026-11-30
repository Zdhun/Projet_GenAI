"""BM25 (Okapi) écrit sans bibliothèque : composant « sans framework » du projet.

score(q, d) = somme sur les termes t de q de
    idf(t) * f(t, d) * (k1 + 1) / (f(t, d) + k1 * (1 - b + b * |d| / avgdl))
avec idf(t) = ln(1 + (N - n(t) + 0.5) / (n(t) + 0.5)), toujours positif.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Callable, Sequence

from .text import tokenize


class BM25:
    def __init__(
        self,
        documents: Sequence[str],
        k1: float = 1.5,
        b: float = 0.75,
        tokenizer: Callable[[str], list[str]] = tokenize,
    ) -> None:
        self.k1 = k1
        self.b = b
        self.tokenizer = tokenizer
        self.term_freqs: list[Counter[str]] = []
        self.doc_lens: list[int] = []
        doc_freq: Counter[str] = Counter()
        for doc in documents:
            tokens = tokenizer(doc)
            tf = Counter(tokens)
            self.term_freqs.append(tf)
            self.doc_lens.append(len(tokens))
            doc_freq.update(tf.keys())
        self.n_docs = len(documents)
        self.avgdl = (sum(self.doc_lens) / self.n_docs) if self.n_docs else 0.0
        self.idf = {
            term: math.log(1 + (self.n_docs - df + 0.5) / (df + 0.5))
            for term, df in doc_freq.items()
        }

    def score(self, query: str) -> list[float]:
        """Score BM25 de la requête pour chaque document (dans l'ordre d'origine)."""
        terms = self.tokenizer(query)
        scores = [0.0] * self.n_docs
        if not self.n_docs or not terms:
            return scores
        for i, tf in enumerate(self.term_freqs):
            norm = self.k1 * (1 - self.b + self.b * self.doc_lens[i] / self.avgdl)
            total = 0.0
            for term in terms:
                freq = tf.get(term)
                if freq:
                    total += self.idf[term] * freq * (self.k1 + 1) / (freq + norm)
            scores[i] = total
        return scores

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        """Renvoie les k meilleurs (indice du document, score), score décroissant, score > 0."""
        scores = self.score(query)
        ranked = sorted(
            ((i, s) for i, s in enumerate(scores) if s > 0),
            key=lambda pair: (-pair[1], pair[0]),
        )
        return ranked[:k]

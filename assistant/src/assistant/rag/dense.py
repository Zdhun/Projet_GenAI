"""Recherche dense : embeddings multilingues calculés en local (CPU), sans clé d'API.

Modèle par défaut : intfloat/multilingual-e5-small, qui attend les préfixes
« query: » et « passage: ». Les vecteurs sont normalisés : produit scalaire = cosinus.
Les embeddings du corpus sont mis en cache sur disque (clé = modèle + empreinte des passages).
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Sequence

import numpy as np


def _fingerprint(model_name: str, texts: Sequence[str]) -> str:
    h = hashlib.sha256(model_name.encode())
    for t in texts:
        h.update(b"\x00" + t.encode("utf-8"))
    return h.hexdigest()[:16]


class DenseIndex:
    def __init__(self, model_name: str, passages: Sequence[str], cache_dir: Path) -> None:
        from sentence_transformers import SentenceTransformer  # import lent : à la demande

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self._e5 = "e5" in model_name.lower()
        cache_dir.mkdir(parents=True, exist_ok=True)
        safe = model_name.replace("/", "__")
        cache = cache_dir / f"dense_{safe}_{_fingerprint(model_name, passages)}.npy"
        if cache.exists():
            self.vectors = np.load(cache)
        else:
            self.vectors = self._encode(passages, prefix="passage: ")
            np.save(cache, self.vectors)

    def _encode(self, texts: Sequence[str], prefix: str) -> np.ndarray:
        inputs = [prefix + t for t in texts] if self._e5 else list(texts)
        vectors = self.model.encode(
            inputs,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=len(inputs) > 100,
            convert_to_numpy=True,
        )
        return vectors.astype(np.float32)

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        q = self._encode([query], prefix="query: ")[0]
        scores = self.vectors @ q
        k = min(k, len(scores))
        top = np.argpartition(-scores, k - 1)[:k]
        top = top[np.argsort(-scores[top], kind="stable")]
        return [(int(i), float(scores[i])) for i in top]

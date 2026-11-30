"""Recherche hybride : BM25 + embeddings, fusionnés par RRF.

Trois modes, pour pouvoir comparer « un changement à la fois » :
- "bm25"   : lexical seul
- "dense"  : embeddings seuls
- "hybrid" : fusion RRF des deux (mode par défaut du niveau 1)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..config import CHUNKS_FILE, CORPUS_FILE, INDEX_DIR, RetrievalSettings
from ..corpus import load_corpus
from .bm25 import BM25
from .chunking import Chunk, chunk_corpus
from .fusion import reciprocal_rank_fusion

MODES = ("bm25", "dense", "hybrid")


@dataclass(frozen=True)
class Hit:
    rank: int
    chunk: Chunk
    score: float
    bm25_rank: int | None = None
    dense_rank: int | None = None


class Retriever:
    def __init__(
        self,
        chunks: list[Chunk],
        settings: RetrievalSettings | None = None,
        index_dir: Path = INDEX_DIR,
    ) -> None:
        self.settings = settings or RetrievalSettings()
        self.chunks = chunks
        self.index_dir = index_dir
        self.bm25 = BM25([c.text for c in chunks])
        self._dense = None

    @classmethod
    def from_corpus(
        cls,
        corpus_file: Path = CORPUS_FILE,
        settings: RetrievalSettings | None = None,
        index_dir: Path = INDEX_DIR,
    ) -> "Retriever":
        settings = settings or RetrievalSettings()
        chunks = chunk_corpus(load_corpus(corpus_file), settings.max_chunk_words)
        index_dir.mkdir(parents=True, exist_ok=True)
        with (index_dir / CHUNKS_FILE.name).open("w", encoding="utf-8") as fh:
            for c in chunks:
                fh.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")
        return cls(chunks, settings, index_dir)

    @property
    def dense(self):
        if self._dense is None:
            from .dense import DenseIndex

            self._dense = DenseIndex(
                self.settings.embedding_model, [c.text for c in self.chunks], self.index_dir
            )
        return self._dense

    def search(self, query: str, k: int | None = None, mode: str = "hybrid") -> list[Hit]:
        if mode not in MODES:
            raise ValueError(f"mode inconnu : {mode!r} (attendu : {', '.join(MODES)})")
        k = k or self.settings.top_k
        depth = max(self.settings.candidates, k)

        bm25_hits = self.bm25.search(query, depth) if mode in ("bm25", "hybrid") else []
        dense_hits = self.dense.search(query, depth) if mode in ("dense", "hybrid") else []
        bm25_rank = {i: r for r, (i, _) in enumerate(bm25_hits, start=1)}
        dense_rank = {i: r for r, (i, _) in enumerate(dense_hits, start=1)}

        if mode == "bm25":
            ranked = bm25_hits
        elif mode == "dense":
            ranked = dense_hits
        else:
            ranked = reciprocal_rank_fusion(
                [[i for i, _ in bm25_hits], [i for i, _ in dense_hits]],
                k=self.settings.rrf_k,
            )

        return [
            Hit(
                rank=r,
                chunk=self.chunks[i],
                score=float(score),
                bm25_rank=bm25_rank.get(i),
                dense_rank=dense_rank.get(i),
            )
            for r, (i, score) in enumerate(ranked[:k], start=1)
        ]

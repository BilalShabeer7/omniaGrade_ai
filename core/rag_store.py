from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import CONFIG


@dataclass
class Chunk:
    text: str
    source: str
    embedding: np.ndarray


class VectorStore:
    def __init__(self, embedder):
        self.embedder = embedder
        self.chunks: List[Chunk] = []
        self._matrix_cache: np.ndarray | None = None

    def _chunk_text(self, text: str) -> List[str]:
        words = text.split()
        step = max(1, CONFIG.rag_chunk_words - CONFIG.rag_chunk_overlap)
        return [
            " ".join(words[i : i + CONFIG.rag_chunk_words])
            for i in range(0, len(words), step)
        ]

    def add_document(self, text: str, source: str) -> int:
        parts = [p for p in self._chunk_text(text) if p.strip()]
        if not parts:
            return 0
        embeddings = self.embedder.encode(parts, batch_size=32, normalize_embeddings=True)
        for p, emb in zip(parts, embeddings):
            self.chunks.append(Chunk(text=p, source=source, embedding=np.asarray(emb, dtype=np.float32)))
        self._matrix_cache = None
        return len(parts)

    def retrieve(self, query: str, top_k: int = CONFIG.rag_top_k) -> List[Tuple[str, str, float]]:
        if not self.chunks:
            return []
        if self._matrix_cache is None:
            self._matrix_cache = np.vstack([c.embedding for c in self.chunks])
        q_emb = np.asarray(self.embedder.encode([query], normalize_embeddings=True), dtype=np.float32)
        scores = cosine_similarity(q_emb, self._matrix_cache)[0]
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [
            (self.chunks[i].text, self.chunks[i].source, float(scores[i]))
            for i in top_idx
            if scores[i] >= CONFIG.rag_min_score
        ]

    def clear(self) -> None:
        self.chunks.clear()
        self._matrix_cache = None

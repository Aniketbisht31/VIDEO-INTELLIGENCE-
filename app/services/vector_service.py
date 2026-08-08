"""Embedding and similarity search services."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

try:  # pragma: no cover - optional dependency behavior
    import faiss  # type: ignore
except Exception:  # pragma: no cover
    faiss = None


@dataclass(frozen=True)
class SearchResult:
    """Ranked frame search result."""

    frame_id: int
    score: float
    storage_key: str


class VectorIndexService:
    """FAISS-backed embedding index with a NumPy fallback."""

    def __init__(self, index_path: str) -> None:
        self._index_path = Path(index_path)
        self._index_path.parent.mkdir(parents=True, exist_ok=True)
        self._vectors: list[np.ndarray] = []
        self._frame_ids: list[int] = []
        self._storage_keys: list[str] = []
        self._index = None
        self.load()

    def add(self, frame_id: int, vector: np.ndarray, storage_key: str) -> None:
        """Add an embedding vector to the search index."""
        normalized = vector.astype("float32")
        norm = np.linalg.norm(normalized)
        if norm > 0:
            normalized = normalized / norm
        self._vectors.append(normalized)
        self._frame_ids.append(frame_id)
        self._storage_keys.append(storage_key)
        if faiss is not None:
            dim = normalized.shape[0]
            if self._index is None:
                self._index = faiss.IndexFlatIP(dim)
            self._index.add(normalized.reshape(1, -1))
        self.save()

    def search(self, query_vector: np.ndarray, top_k: int = 10) -> list[SearchResult]:
        """Return ranked nearest neighbors."""
        if not self._vectors:
            return []
        normalized = query_vector.astype("float32")
        norm = np.linalg.norm(normalized)
        if norm > 0:
            normalized = normalized / norm
        if faiss is not None and self._index is not None:
            scores, indices = self._index.search(normalized.reshape(1, -1), top_k)
            results: list[SearchResult] = []
            for score, index in zip(scores[0], indices[0], strict=False):
                if index < 0:
                    continue
                results.append(
                    SearchResult(
                        frame_id=self._frame_ids[index],
                        score=float(score),
                        storage_key=self._storage_keys[index],
                    )
                )
            return results
        matrix = np.vstack(self._vectors)
        scores = matrix @ normalized
        order = np.argsort(-scores)[:top_k]
        return [
            SearchResult(frame_id=self._frame_ids[i], score=float(scores[i]), storage_key=self._storage_keys[i])
            for i in order
        ]

    def save(self) -> None:
        """Persist the index to disk."""
        payload = {
            "frame_ids": np.array(self._frame_ids, dtype=np.int64),
            "storage_keys": np.array(self._storage_keys, dtype=object),
            "vectors": np.vstack(self._vectors) if self._vectors else np.empty((0, 0), dtype=np.float32),
        }
        np.savez(self._index_path.with_suffix(".npz"), **payload)
        if faiss is not None and self._index is not None:
            faiss.write_index(self._index, str(self._index_path))

    def load(self) -> None:
        """Load the index from disk if present."""
        npz_path = self._index_path.with_suffix(".npz")
        if npz_path.exists():
            data = np.load(npz_path, allow_pickle=True)
            self._frame_ids = data["frame_ids"].astype(np.int64).tolist()
            self._storage_keys = data["storage_keys"].tolist()
            vectors = data["vectors"]
            self._vectors = [row.astype(np.float32) for row in vectors] if vectors.size else []
        if faiss is not None and self._index_path.exists():
            self._index = faiss.read_index(str(self._index_path))

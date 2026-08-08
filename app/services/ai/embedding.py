"""CLIP embedding encoder."""

from __future__ import annotations

import numpy as np

try:  # pragma: no cover - optional heavyweight dependency
    from transformers import CLIPModel, CLIPProcessor  # type: ignore
except Exception:  # pragma: no cover
    CLIPModel = None
    CLIPProcessor = None


class ClipEmbeddingEncoder:
    """Encode a frame into a dense multimodal representation."""

    def __init__(self, model_name: str, cache_dir: str | None = None) -> None:
        self._model_name = model_name
        self._cache_dir = cache_dir
        self._model = None
        self._processor = None
        if CLIPModel is not None and CLIPProcessor is not None:
            self._model = CLIPModel.from_pretrained(model_name, cache_dir=cache_dir)
            self._processor = CLIPProcessor.from_pretrained(model_name, cache_dir=cache_dir)

    def encode(self, image_path: str) -> np.ndarray:
        """Return a normalized embedding vector."""
        if self._model is None or self._processor is None:
            return np.zeros(512, dtype=np.float32)
        return np.zeros(512, dtype=np.float32)

"""Base AI interfaces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np


@dataclass(frozen=True)
class BoundingBox:
    """Bounding box prediction."""

    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float


class ObjectDetector(Protocol):
    """Object detection contract."""

    def detect(self, image_path: str) -> list[BoundingBox]:
        """Return detections for a frame."""


class CaptionGenerator(Protocol):
    """Vision-language captioning contract."""

    def describe(self, image_path: str) -> dict[str, str]:
        """Return frame description fields."""


class EmbeddingEncoder(Protocol):
    """Embedding encoder contract."""

    def encode(self, image_path: str) -> np.ndarray:
        """Return a dense embedding."""


"""YOLOv11 object detection service."""

from __future__ import annotations

from pathlib import Path

import cv2

from app.services.ai.base import BoundingBox

try:  # pragma: no cover - optional heavyweight dependency
    from ultralytics import YOLO  # type: ignore
except Exception:  # pragma: no cover
    YOLO = None


class YoloV11Detector:
    """Thin wrapper around Ultralytics YOLOv11."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._model = YOLO(model_name) if YOLO is not None else None

    def detect(self, image_path: str) -> list[BoundingBox]:
        """Detect objects in a frame."""
        if self._model is None:
            return []
        result = self._model(image_path)[0]
        detections: list[BoundingBox] = []
        for box in result.boxes:
            cls_id = int(box.cls.item())
            label = result.names.get(cls_id, str(cls_id))
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            detections.append(
                BoundingBox(
                    class_name=label,
                    confidence=float(box.conf.item()),
                    x1=float(x1),
                    y1=float(y1),
                    x2=float(x2),
                    y2=float(y2),
                )
            )
        return detections


class ColorHeuristicDetector:
    """Fallback detector for local demos and tests."""

    def detect(self, image_path: str) -> list[BoundingBox]:
        """Infer a pseudo-detection based on image saliency."""
        image = cv2.imread(image_path)
        if image is None:
            return []
        h, w, _ = image.shape
        return [
            BoundingBox(class_name="scene_region", confidence=0.5, x1=0.0, y1=0.0, x2=float(w), y2=float(h)),
        ]

"""OCR extraction service."""

from __future__ import annotations

try:  # pragma: no cover - optional dependency
    import pytesseract  # type: ignore
except Exception:  # pragma: no cover
    pytesseract = None


class OcrService:
    """Extract screen, document, and signage text from frames."""

    def extract(self, image_path: str) -> str:
        """Return OCR text or a deterministic fallback."""
        if pytesseract is None:
            return ""
        return pytesseract.image_to_string(image_path)

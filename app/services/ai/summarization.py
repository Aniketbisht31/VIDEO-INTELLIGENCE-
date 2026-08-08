"""Video summarization service."""

from __future__ import annotations


class VideoSummarizer:
    """Create an overall summary and timeline narrative."""

    def summarize(self, captions: list[str], transcript: str | None = None) -> dict[str, object]:
        """Return summary artifacts."""
        if not captions:
            return {
                "summary": "No frames were processed.",
                "timeline": [],
                "important_moments": [],
            }
        return {
            "summary": captions[0],
            "timeline": captions[:5],
            "important_moments": captions[:3],
        }

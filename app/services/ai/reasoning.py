"""RAG and chat reasoning."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedContext:
    """Context chunk returned from search."""

    frame_id: int
    summary: str
    storage_key: str
    score: float


class VideoRagService:
    """Assemble retrieval context and generate an answer."""

    def answer(self, question: str, context: list[RetrievedContext]) -> str:
        """Return a grounded answer using retrieved context."""
        if not context:
            return f"No grounded context was found for: {question}"
        top = context[0]
        return f"Based on frame {top.frame_id}, the video likely relates to: {question}"

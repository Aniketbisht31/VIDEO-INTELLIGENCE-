"""Query log repository."""

from __future__ import annotations

from app.models.query import QueryLog
from app.repositories.base import Repository


class QueryRepository(Repository[QueryLog]):
    """Store video chat/search queries."""

    async def add(self, query_type: str, query_text: str, video_id: int | None, user_id: int | None, answer_text: str | None) -> QueryLog:
        """Create a query log row."""
        row = QueryLog(
            query_type=query_type,
            query_text=query_text,
            video_id=video_id,
            user_id=user_id,
            answer_text=answer_text,
        )
        self.session.add(row)
        await self.session.commit()
        await self.session.refresh(row)
        return row

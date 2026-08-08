"""Frame repository."""

from __future__ import annotations

from sqlalchemy import select

from app.models.frame import Frame
from app.repositories.base import Repository


class FrameRepository(Repository[Frame]):
    """Persist and retrieve frames."""

    async def list_by_video(self, video_id: int) -> list[Frame]:
        """Fetch frames for a given video."""
        result = await self.session.scalars(select(Frame).where(Frame.video_id == video_id))
        return list(result.all())

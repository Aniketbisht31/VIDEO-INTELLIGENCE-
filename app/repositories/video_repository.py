"""Video repository."""

from __future__ import annotations

from sqlalchemy import select

from app.models.video import Video
from app.repositories.base import Repository


class VideoRepository(Repository[Video]):
    """Persist and retrieve videos."""

    async def get_by_id(self, video_id: int) -> Video | None:
        """Fetch a video by id."""
        return await self.session.get(Video, video_id)

    async def list_by_user(self, user_id: int) -> list[Video]:
        """Fetch all videos for a user."""
        result = await self.session.scalars(select(Video).where(Video.user_id == user_id))
        return list(result.all())

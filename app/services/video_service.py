"""Video domain services."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import cv2
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.video import Video
from app.services.storage import LocalStorageService


@dataclass(frozen=True)
class VideoMetadata:
    """Extracted video metadata."""

    fps: float | None
    duration_seconds: float | None
    width: int | None
    height: int | None


class VideoService:
    """Video ingestion and metadata extraction."""

    def __init__(self, storage: LocalStorageService) -> None:
        self._storage = storage

    async def upload_video(self, session: AsyncSession, user_id: int, file: UploadFile) -> Video:
        """Store a video and persist its metadata."""
        stored = await self._storage.save_upload(file, prefix="videos")
        metadata = self._extract_metadata(Path(stored.path))
        video = Video(
            user_id=user_id,
            storage_path=stored.path,
            original_filename=file.filename or "video",
            content_type=file.content_type or "application/octet-stream",
            fps=metadata.fps,
            duration_seconds=metadata.duration_seconds,
            width=metadata.width,
            height=metadata.height,
            status="uploaded",
        )
        session.add(video)
        await session.commit()
        await session.refresh(video)
        return video

    async def get_video(self, session: AsyncSession, video_id: int) -> Video | None:
        """Load a video by identifier."""
        return await session.get(Video, video_id)

    async def mark_processing(self, session: AsyncSession, video_id: int) -> str:
        """Mark a video as queued for processing."""
        video = await session.get(Video, video_id)
        if video is None:
            raise ValueError("Video not found")
        video.status = "queued"
        await session.commit()
        return f"video-process-{video_id}"

    async def list_videos_for_user(self, session: AsyncSession, user_id: int) -> list[Video]:
        """Return the current user's videos."""
        result = await session.scalars(select(Video).where(Video.user_id == user_id))
        return list(result.all())

    def _extract_metadata(self, path: Path) -> VideoMetadata:
        """Extract structural metadata with OpenCV."""
        capture = cv2.VideoCapture(str(path))
        try:
            fps = capture.get(cv2.CAP_PROP_FPS) or None
            frame_count = capture.get(cv2.CAP_PROP_FRAME_COUNT) or None
            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0) or None
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0) or None
            duration = (frame_count / fps) if frame_count and fps else None
            return VideoMetadata(fps=fps, duration_seconds=duration, width=width, height=height)
        finally:
            capture.release()

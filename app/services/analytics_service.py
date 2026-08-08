"""Analytics aggregation service."""

from __future__ import annotations

from collections import Counter

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analytics import AnalyticsSnapshot
from app.models.detection import Detection
from app.models.frame import Frame


class AnalyticsService:
    """Aggregate detection and scene statistics."""

    async def build_analytics(self, session: AsyncSession, video_id: int) -> dict[str, object]:
        """Compute analytics for a video."""
        detections = await session.scalars(
            select(Detection)
            .join(Frame, Detection.frame_id == Frame.id)
            .where(Frame.video_id == video_id)
        )
        items = detections.all()
        counts = Counter(d.class_name for d in items)
        people = counts.get("person", 0)
        vehicles = sum(counts.get(name, 0) for name in ("car", "bus", "truck", "motorcycle", "bicycle"))
        return {
            "video_id": video_id,
            "people": people,
            "vehicles": vehicles,
            "scene_statistics": {},
            "object_frequency": dict(counts),
        }

    async def persist_metric(self, session: AsyncSession, video_id: int, metric_name: str, metric_value: int) -> None:
        """Persist a metric snapshot."""
        snapshot = AnalyticsSnapshot(video_id=video_id, metric_name=metric_name, metric_value=metric_value)
        session.add(snapshot)
        await session.commit()

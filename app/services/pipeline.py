"""Video processing pipeline abstractions."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.caption import Caption
from app.models.detection import Detection
from app.models.embedding import Embedding
from app.models.frame import Frame
from app.models.timeline import TimelineEvent
from app.models.video import Video


@dataclass(frozen=True)
class FrameArtifact:
    """Frame extraction result."""

    frame_index: int
    timestamp_seconds: float
    path: str
    is_keyframe: bool


class VideoProcessingPipeline:
    """Orchestrates extraction, detection, captioning, transcription, and indexing."""

    def extract_frames(self, video_path: str, output_dir: str, interval_seconds: int | None = None) -> list[FrameArtifact]:
        """Extract representative frames from a video."""
        interval = interval_seconds or settings.frame_interval_seconds
        capture = cv2.VideoCapture(video_path)
        try:
            fps = capture.get(cv2.CAP_PROP_FPS) or 0
            frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            if fps <= 0 or frame_count <= 0:
                return []
            step = max(1, int(fps * interval))
            output = Path(output_dir)
            output.mkdir(parents=True, exist_ok=True)
            artifacts: list[FrameArtifact] = []
            for frame_index in range(0, frame_count, step):
                capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
                ok, frame = capture.read()
                if not ok:
                    continue
                timestamp = frame_index / fps
                path = output / f"frame_{frame_index:06d}.jpg"
                cv2.imwrite(str(path), frame)
                artifacts.append(FrameArtifact(frame_index=frame_index, timestamp_seconds=timestamp, path=str(path), is_keyframe=True))
            return artifacts
        finally:
            capture.release()

    async def persist_frames(self, session: AsyncSession, video: Video, frames: list[FrameArtifact]) -> list[Frame]:
        """Persist extracted frames."""
        persisted: list[Frame] = []
        for artifact in frames:
            frame = Frame(
                video_id=video.id,
                frame_index=artifact.frame_index,
                timestamp_seconds=artifact.timestamp_seconds,
                image_path=artifact.path,
                is_keyframe=artifact.is_keyframe,
            )
            session.add(frame)
            persisted.append(frame)
        await session.commit()
        for frame in persisted:
            await session.refresh(frame)
        return persisted

    async def persist_detection(self, session: AsyncSession, frame_id: int, class_name: str, confidence: float, box: tuple[float, float, float, float]) -> Detection:
        """Persist a single detection."""
        x1, y1, x2, y2 = box
        detection = Detection(
            frame_id=frame_id,
            class_name=class_name,
            confidence=confidence,
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
        )
        session.add(detection)
        await session.commit()
        await session.refresh(detection)
        return detection

    async def persist_caption(
        self,
        session: AsyncSession,
        frame_id: int,
        caption: str,
        scene: str | None = None,
        activities: str | None = None,
        environment: str | None = None,
        important_events: str | None = None,
    ) -> Caption:
        """Persist a caption row."""
        row = Caption(
            frame_id=frame_id,
            caption=caption,
            scene=scene,
            activities=activities,
            environment=environment,
            important_events=important_events,
        )
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row

    async def persist_embedding(self, session: AsyncSession, frame_id: int, model_name: str, vector: np.ndarray, storage_key: str) -> Embedding:
        """Persist embedding metadata."""
        row = Embedding(frame_id=frame_id, model_name=model_name, vector_dim=int(vector.shape[0]), storage_key=storage_key)
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row

    async def persist_timeline_event(self, session: AsyncSession, video_id: int, timestamp_seconds: float, title: str, description: str) -> TimelineEvent:
        """Persist a semantic timeline event."""
        event = TimelineEvent(
            video_id=video_id,
            timestamp_seconds=timestamp_seconds,
            title=title,
            description=description,
        )
        session.add(event)
        await session.commit()
        await session.refresh(event)
        return event

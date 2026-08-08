"""Background tasks."""

from __future__ import annotations

from celery import shared_task


@shared_task(name="app.workers.tasks.process_video")
def process_video_task(video_id: int) -> dict[str, object]:
    """Stub for asynchronous video processing."""
    return {"video_id": video_id, "status": "processed"}

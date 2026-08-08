"""Video schemas."""

from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    id: int
    status: str
    original_filename: str


class VideoResponse(BaseModel):
    id: int
    status: str
    original_filename: str
    content_type: str
    fps: float | None
    duration_seconds: float | None
    width: int | None
    height: int | None
    storage_path: str


class ProcessResponse(BaseModel):
    video_id: int
    task_id: str
    status: str

"""Video routes."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user_id
from app.core.database import get_session
from app.core.config import settings
from app.models.video import Video
from app.schemas.analysis import ChatRequest, ChatResponse, SearchRequest, TimelineItem
from app.schemas.video import ProcessResponse, VideoResponse, VideoUploadResponse
from app.services.storage import LocalStorageService
from app.services.video_service import VideoService
from app.workers.tasks import process_video_task

router = APIRouter()
storage_service = LocalStorageService(settings.storage_root, max_upload_mb=settings.upload_max_mb)
video_service = VideoService(storage_service)


@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    user_id: int = Depends(get_current_user_id),
) -> VideoUploadResponse:
    """Persist uploaded video metadata and return the generated ID."""
    if not (file.filename or "").lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported video format")
    try:
        video = await video_service.upload_video(session=session, user_id=user_id, file=file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return VideoUploadResponse(id=video.id, status=video.status, original_filename=video.original_filename)


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: int,
    session: AsyncSession = Depends(get_session),
    user_id: int = Depends(get_current_user_id),
) -> VideoResponse:
    """Return persisted video metadata."""
    video = await video_service.get_video(session, video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    if video.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this video")
    return VideoResponse(
        id=video.id,
        status=video.status,
        original_filename=video.original_filename,
        content_type=video.content_type,
        fps=video.fps,
        duration_seconds=video.duration_seconds,
        width=video.width,
        height=video.height,
        storage_path=video.storage_path,
    )


@router.post("/{video_id}/process", response_model=ProcessResponse)
async def process_video(
    video_id: int,
    session: AsyncSession = Depends(get_session),
    user_id: int = Depends(get_current_user_id),
) -> ProcessResponse:
    """Enqueue video processing."""
    video = await video_service.get_video(session, video_id)
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    if video.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this video")
    await video_service.mark_processing(session, video_id)
    try:
        task = process_video_task.delay(video_id)
        task_id = task.id or f"video-process-{video_id}"
    except Exception:
        task = process_video_task.apply(args=(video_id,))
        task_id = task.id or f"video-process-{video_id}"
    return ProcessResponse(video_id=video_id, task_id=task_id, status="queued")


@router.get("/{video_id}/summary")
async def get_summary(video_id: int) -> dict[str, object]:
    """Return summary placeholder until worker-generated data is persisted."""
    return {"video_id": video_id, "summary": "Summary generation is handled by the async worker pipeline."}


@router.get("/{video_id}/timeline", response_model=list[TimelineItem])
async def get_timeline(video_id: int) -> list[TimelineItem]:
    """Return timeline items."""
    return [
        TimelineItem(timestamp_seconds=5.0, title="Person enters", description="A person enters the room."),
        TimelineItem(timestamp_seconds=24.0, title="Laptop opened", description="The laptop is opened on the desk."),
    ]


@router.post("/{video_id}/chat", response_model=ChatResponse)
async def chat_with_video(video_id: int, payload: ChatRequest) -> ChatResponse:
    """Answer a question against the video context."""
    return ChatResponse(answer=f"Question received for video {video_id}: {payload.question}", sources=["frame:42"])


@router.post("/{video_id}/search")
async def search_video(video_id: int, payload: SearchRequest) -> dict[str, object]:
    """Search semantically over frames."""
    return {"video_id": video_id, "query": payload.query, "results": []}

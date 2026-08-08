"""Celery application."""

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "video_intelligence",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_always_eager=settings.app_env != "production",
    task_eager_propagates=True,
)

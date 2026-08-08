"""Root API router."""

from fastapi import APIRouter

from app.api.routes import analytics, auth, health, videos

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(videos.router, prefix="/video", tags=["videos"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

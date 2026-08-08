"""Analytics routes."""

from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def analytics() -> dict[str, object]:
    """Return aggregate analytics placeholder."""
    return {
        "people": 0,
        "vehicles": 0,
        "scene_statistics": {},
        "object_frequency": {},
    }

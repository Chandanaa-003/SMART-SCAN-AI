"""Service health check endpoint."""

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return simple service health status."""
    settings = get_settings()
    return {"status": "ok", "service": settings.app_name}

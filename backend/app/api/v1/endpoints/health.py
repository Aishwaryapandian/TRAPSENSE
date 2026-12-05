from datetime import datetime, timezone
from fastapi import APIRouter
from app.core.config import settings
from app.schemas.health import HealthResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check endpoint",
    description="Returns the operational status, version, and environment configuration of the TRAPSENSE backend.",
)
async def check_health() -> HealthResponse:
    """Verify backend operational status."""
    return HealthResponse(
        status="ok",
        service="trapsense-backend",
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc),
    )

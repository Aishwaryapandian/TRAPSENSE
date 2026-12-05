
from fastapi import APIRouter, Depends

from app.api.v1.endpoints import (
    analysis,
    adaptive,
    auth,
    decoys,
    health,
    scoring,
)
from app.core.security import require_admin

api_router = APIRouter()

# Public endpoints
api_router.include_router(health.router, tags=["System Health"])
api_router.include_router(auth.router)

# Admin-only endpoints
admin_protection = [Depends(require_admin)]

api_router.include_router(
    decoys.router,
    dependencies=admin_protection,
)
api_router.include_router(
    analysis.router,
    dependencies=admin_protection,
)
api_router.include_router(
    scoring.router,
    dependencies=admin_protection,
)
api_router.include_router(
    adaptive.router,
    dependencies=admin_protection,
)

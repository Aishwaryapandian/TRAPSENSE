
from fastapi import APIRouter
from app.api.v1.endpoints import analysis, adaptive, decoys, health, scoring

api_router = APIRouter()
api_router.include_router(health.router, tags=["System Health"])
api_router.include_router(decoys.router)
api_router.include_router(analysis.router)
api_router.include_router(scoring.router)
api_router.include_router(adaptive.router)

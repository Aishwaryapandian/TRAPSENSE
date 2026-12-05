
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.decoys.adaptive_engine import select_adaptive_response

router = APIRouter(prefix="/adaptive", tags=["Adaptive Deception"])


class AdaptiveRequest(BaseModel):
    categories: list[str] = Field(default_factory=list)
    engagement_score: float = Field(default=0, ge=0, le=100)


@router.post("/preview")
def preview_adaptive_response(request: AdaptiveRequest):
    result = select_adaptive_response(
        categories=request.categories,
        engagement_score=request.engagement_score,
    )
    return {
        "categories": request.categories,
        "engagement_score": request.engagement_score,
        **result,
        "mode": "preview_only",
    }

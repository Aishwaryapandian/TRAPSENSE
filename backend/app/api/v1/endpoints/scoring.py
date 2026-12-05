
"""API endpoints for deception engagement scoring."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.models.attacker_behavior import AttackerBehaviorProfile
from app.schemas.scoring import ScoringResponse
from app.services.scoring.scorer import calculate_effectiveness_score

router = APIRouter(prefix="/scoring", tags=["Deception Scoring"])


@router.get("/profiles/{source_ip}", response_model=ScoringResponse)
async def score_profile(
    source_ip: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Calculate a decoy engagement score for an analyzed source IP."""
    result = await session.execute(
        select(AttackerBehaviorProfile).where(
            AttackerBehaviorProfile.source_ip == source_ip
        )
    )
    profile = result.scalar_one_or_none()

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail=f"No behavior profile found for source IP: {source_ip}",
        )

    score_result = calculate_effectiveness_score(
        total_requests=profile.total_requests,
        unique_paths=profile.unique_paths,
        sensitive_path_attempts=profile.sensitive_path_attempts,
        repetition_ratio=profile.repetition_ratio,
        duration_seconds=profile.duration_seconds,
    )

    return ScoringResponse(
        source_ip=profile.source_ip,
        **score_result,
    )

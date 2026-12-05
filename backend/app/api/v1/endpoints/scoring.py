
"""API endpoints for decoy engagement scoring."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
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
    decoy_id: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_db_session),
):
    query = select(AttackerBehaviorProfile).where(
        AttackerBehaviorProfile.source_ip == source_ip
    )

    if decoy_id:
        query = query.where(
            AttackerBehaviorProfile.decoy_id == decoy_id
        )

    result = await session.execute(query)
    profiles = result.scalars().all()

    if not profiles:
        raise HTTPException(
            status_code=404,
            detail="Attacker behavior profile not found.",
        )

    if len(profiles) > 1:
        raise HTTPException(
            status_code=409,
            detail="This IP has profiles for multiple decoys. Provide decoy_id.",
        )

    profile = profiles[0]

    score_result = calculate_effectiveness_score(
        total_requests=profile.total_requests,
        unique_paths=profile.unique_paths,
        sensitive_path_attempts=profile.sensitive_path_attempts,
        repetition_ratio=profile.repetition_ratio,
        duration_seconds=profile.duration_seconds,
    )

    return ScoringResponse(
        source_ip=profile.source_ip,
        decoy_id=profile.decoy_id,
        **score_result,
    )

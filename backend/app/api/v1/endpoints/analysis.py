
"""API endpoints for attacker behavior analysis."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import String, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.models.attacker_behavior import AttackerBehaviorProfile
from app.schemas.analysis import (
    AnalysisRunResponse,
    AttackerBehaviorProfileListResponse,
    AttackerBehaviorProfileRead,
)
from app.services.analysis.analyzer import behavior_analyzer

router = APIRouter(prefix="/analysis", tags=["Behavior Analysis"])


@router.post("/run", response_model=AnalysisRunResponse)
async def run_analysis(session: AsyncSession = Depends(get_db_session)):
    summary = await behavior_analyzer.analyze_all(session)
    return AnalysisRunResponse(**summary)


@router.get("/profiles", response_model=AttackerBehaviorProfileListResponse)
async def list_profiles(
    source_ip: Optional[str] = Query(None),
    decoy_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db_session),
):
    query = select(AttackerBehaviorProfile)
    count_query = select(func.count()).select_from(
        AttackerBehaviorProfile
    )

    if source_ip:
        query = query.where(
            AttackerBehaviorProfile.source_ip == source_ip
        )
        count_query = count_query.where(
            AttackerBehaviorProfile.source_ip == source_ip
        )

    if decoy_id:
        query = query.where(
            AttackerBehaviorProfile.decoy_id == decoy_id
        )
        count_query = count_query.where(
            AttackerBehaviorProfile.decoy_id == decoy_id
        )

    if category:
        category_filter = (
            AttackerBehaviorProfile.classified_categories
            .cast(String)
            .contains(category)
        )
        query = query.where(category_filter)
        count_query = count_query.where(category_filter)

    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    query = (
        query.order_by(AttackerBehaviorProfile.last_seen.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await session.execute(query)
    items = result.scalars().all()

    return AttackerBehaviorProfileListResponse(
        total=total,
        items=[
            AttackerBehaviorProfileRead.model_validate(item)
            for item in items
        ],
        limit=limit,
        offset=offset,
    )


@router.get("/profiles/{source_ip}", response_model=AttackerBehaviorProfileRead)
async def get_profile(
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

    return AttackerBehaviorProfileRead.model_validate(profiles[0])

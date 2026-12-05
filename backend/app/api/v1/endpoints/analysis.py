"""API endpoints for the Attacker Behavior Analysis subsystem.

Routes:
  POST /api/v1/analysis/run          — trigger analysis of all captured interactions
  GET  /api/v1/analysis/profiles     — paginated list of attacker behavior profiles
  GET  /api/v1/analysis/profiles/{source_ip} — single profile detail
"""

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
    """Trigger behavior analysis on all captured decoy interactions.

    Groups interactions by source IP, applies the rule-based classifier,
    computes metrics, and upserts AttackerBehaviorProfile records.
    """
    summary = await behavior_analyzer.analyze_all(session)
    return AnalysisRunResponse(**summary)


@router.get("/profiles", response_model=AttackerBehaviorProfileListResponse)
async def list_profiles(
    source_ip: Optional[str] = Query(None, description="Filter by source IP address"),
    category: Optional[str] = Query(None, description="Filter by classified category"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db_session),
):
    """Paginated list of attacker behavior profiles with optional filters."""
    # Build query
    query = select(AttackerBehaviorProfile)
    count_query = select(func.count()).select_from(AttackerBehaviorProfile)

    if source_ip:
        query = query.where(AttackerBehaviorProfile.source_ip == source_ip)
        count_query = count_query.where(AttackerBehaviorProfile.source_ip == source_ip)

    # Category filtering — JSON array contains check
    # For SQLite we use a simple LIKE on the JSON text representation
    if category:
        query = query.where(
            AttackerBehaviorProfile.classified_categories.cast(String).contains(category)
        )
        count_query = count_query.where(
            AttackerBehaviorProfile.classified_categories.cast(String).contains(category)
        )

    # Total count
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()

    # Fetch page
    query = query.order_by(AttackerBehaviorProfile.last_seen.desc()).offset(offset).limit(limit)
    result = await session.execute(query)
    items = result.scalars().all()

    return AttackerBehaviorProfileListResponse(
        total=total,
        items=[AttackerBehaviorProfileRead.model_validate(item) for item in items],
        limit=limit,
        offset=offset,
    )


@router.get("/profiles/{source_ip}", response_model=AttackerBehaviorProfileRead)
async def get_profile(
    source_ip: str,
    session: AsyncSession = Depends(get_db_session),
):
    """Retrieve a single attacker behavior profile by source IP."""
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
    return AttackerBehaviorProfileRead.model_validate(profile)

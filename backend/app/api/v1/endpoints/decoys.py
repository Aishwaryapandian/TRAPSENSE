
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.models.decoy_interaction import DecoyInteraction
from app.schemas.decoy import (
    DecoyInteractionListResponse,
    DecoyInteractionRead,
    DecoyStartRequest,
    DecoyStatusResponse,
    PublicDecoyStatusResponse,
)
from app.services.decoys.manager import decoy_manager


router = APIRouter(prefix="/decoys", tags=["Decoy Services"])


@router.get(
    "/interactions",
    response_model=DecoyInteractionListResponse,
    summary="List recorded decoy interactions",
    description="Retrieve a paginated history of recorded adversary interactions.",
)
async def list_interactions(
    decoy_id: Optional[str] = Query(None, description="Filter by decoy identifier"),
    http_method: Optional[str] = Query(None, description="Filter by HTTP method"),
    source_ip: Optional[str] = Query(None, description="Filter by source IP address"),
    limit: int = Query(50, ge=1, le=500, description="Maximum records to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: AsyncSession = Depends(get_db_session),
) -> DecoyInteractionListResponse:
    """Retrieve recorded interactions from the database."""

    query = select(DecoyInteraction)
    count_query = select(func.count(DecoyInteraction.id))

    if decoy_id:
        query = query.where(DecoyInteraction.decoy_id == decoy_id)
        count_query = count_query.where(DecoyInteraction.decoy_id == decoy_id)

    if http_method:
        query = query.where(
            DecoyInteraction.http_method == http_method.upper()
        )
        count_query = count_query.where(
            DecoyInteraction.http_method == http_method.upper()
        )

    if source_ip:
        query = query.where(DecoyInteraction.source_ip == source_ip)
        count_query = count_query.where(
            DecoyInteraction.source_ip == source_ip
        )

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    query = (
        query.order_by(DecoyInteraction.timestamp.desc())
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    interactions = result.scalars().all()

    return DecoyInteractionListResponse(
        total=total,
        items=list(interactions),
        limit=limit,
        offset=offset,
    )


@router.get(
    "/interactions/{interaction_id}",
    response_model=DecoyInteractionRead,
    summary="Get single interaction details",
    description="Retrieve full metadata for a specific recorded interaction.",
)
async def get_interaction(
    interaction_id: int,
    db: AsyncSession = Depends(get_db_session),
) -> DecoyInteractionRead:
    """Retrieve interaction details by primary key ID."""

    result = await db.execute(
        select(DecoyInteraction).where(
            DecoyInteraction.id == interaction_id
        )
    )

    interaction = result.scalar_one_or_none()

    if interaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {interaction_id} not found.",
        )

    return interaction


@router.get(
    "/public-status",
    response_model=PublicDecoyStatusResponse,
    summary="Get public HTTP decoy status",
    description="Check whether the public HTTP decoy is mounted in the active backend application.",
)
async def get_public_decoy_status(
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> PublicDecoyStatusResponse:
    """Return the operational status of the mounted public decoy."""

    public_decoy = getattr(request.app.state, "public_decoy", None)

    route_mounted = any(
        getattr(route, "path", None) == "/decoy"
        for route in request.app.routes
    )

    is_running = public_decoy is not None and route_mounted

    total_query = select(func.count(DecoyInteraction.id)).where(
        DecoyInteraction.decoy_id == "http-decoy-public"
    )

    count_result = await db.execute(total_query)
    db_count = count_result.scalar_one()

    return PublicDecoyStatusResponse(
        decoy_id="http-decoy-public",
        public_url=f"{str(request.base_url).rstrip('/')}/decoy/",
        is_running=is_running,
        total_recorded_interactions=db_count,
    )


@router.get(
    "/status",
    response_model=DecoyStatusResponse,
    summary="Get primary decoy status",
    description="Check the operational state, port configuration, and interaction metrics of the primary local HTTP decoy.",
)
async def get_decoy_status(
    decoy_id: Optional[str] = Query(None, description="Decoy identifier (defaults to primary)"),
    db: AsyncSession = Depends(get_db_session),
) -> DecoyStatusResponse:
    """Get runtime status of the local decoy service."""

    decoy = decoy_manager.get_or_create_primary_decoy(
        decoy_id=decoy_id
    )

    total_query = select(func.count(DecoyInteraction.id)).where(
        DecoyInteraction.decoy_id == decoy.decoy_id
    )

    count_res = await db.execute(total_query)
    db_count = count_res.scalar_one()

    return DecoyStatusResponse(
        decoy_id=decoy.decoy_id,
        host=decoy.host,
        port=decoy.port,
        is_running=decoy.is_running,
        total_recorded_interactions=db_count,
    )


@router.post(
    "/start",
    response_model=DecoyStatusResponse,
    summary="Start HTTP decoy server",
    description="Start or reconfigure the isolated HTTP decoy server on a local loopback port.",
)
async def start_decoy(
    request: DecoyStartRequest,
    db: AsyncSession = Depends(get_db_session),
) -> DecoyStatusResponse:
    """Start the HTTP decoy on the specified port."""

    decoy = await decoy_manager.start_decoy(
        host=request.host,
        port=request.port,
        decoy_id=request.decoy_id,
    )

    total_query = select(func.count(DecoyInteraction.id)).where(
        DecoyInteraction.decoy_id == decoy.decoy_id
    )

    count_res = await db.execute(total_query)
    db_count = count_res.scalar_one()

    return DecoyStatusResponse(
        decoy_id=decoy.decoy_id,
        host=decoy.host,
        port=decoy.port,
        is_running=decoy.is_running,
        total_recorded_interactions=db_count,
    )


@router.post(
    "/stop",
    response_model=DecoyStatusResponse,
    summary="Stop HTTP decoy server",
    description="Safely stop the active HTTP decoy listener.",
)
async def stop_decoy(
    decoy_id: Optional[str] = Query(None, description="Decoy identifier to stop"),
    db: AsyncSession = Depends(get_db_session),
) -> DecoyStatusResponse:
    """Stop the local decoy listener."""

    decoy = decoy_manager.get_or_create_primary_decoy(
        decoy_id=decoy_id
    )

    await decoy_manager.stop_decoy(decoy.decoy_id)

    total_query = select(func.count(DecoyInteraction.id)).where(
        DecoyInteraction.decoy_id == decoy.decoy_id
    )

    count_res = await db.execute(total_query)
    db_count = count_res.scalar_one()

    return DecoyStatusResponse(
        decoy_id=decoy.decoy_id,
        host=decoy.host,
        port=decoy.port,
        is_running=decoy.is_running,
        total_recorded_interactions=db_count,
    )

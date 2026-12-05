
"""Integration tests for the TRAPSENSE scoring API."""

from datetime import datetime, timezone, timedelta

import pytest
from sqlalchemy import select

from app.core.database import get_db_session
from app.models.decoy_interaction import DecoyInteraction


@pytest.fixture(autouse=True)
async def seed_scoring_interactions():
    """Create isolated sample interactions for scoring tests."""
    source_ip = "192.168.1.100"
    base_time = datetime.now(timezone.utc)

    async for session in get_db_session():
        result = await session.execute(
            select(DecoyInteraction).where(
                DecoyInteraction.source_ip == source_ip
            )
        )

        for item in result.scalars().all():
            await session.delete(item)

        paths = [
            "/admin",
            "/login",
            "/.env",
            "/config/database.yml",
            "/backup/site.zip",
        ]

        for index, path in enumerate(paths):
            session.add(
                DecoyInteraction(
                    decoy_id="test-http-decoy",
                    source_ip=source_ip,
                    source_port=50000 + index,
                    timestamp=base_time + timedelta(seconds=index * 10),
                    http_method="GET",
                    requested_path=path,
                    query_params="",
                    user_agent="TRAPSENSE-test",
                    request_metadata={},
                    response_status=200,
                )
            )

        await session.commit()
        break

    yield

    async for session in get_db_session():
        result = await session.execute(
            select(DecoyInteraction).where(
                DecoyInteraction.source_ip == source_ip
            )
        )

        for item in result.scalars().all():
            await session.delete(item)

        await session.commit()
        break


@pytest.mark.asyncio
async def test_score_existing_profile(async_client):
    analysis_response = await async_client.post(
        "/api/v1/analysis/run"
    )
    assert analysis_response.status_code == 200

    response = await async_client.get(
        "/api/v1/scoring/profiles/192.168.1.100"
    )

    assert response.status_code == 200
    data = response.json()

    assert data["source_ip"] == "192.168.1.100"
    assert 0 <= data["score"] <= 100

    assert set(data["components"]) == {
        "request_volume",
        "path_exploration",
        "sensitive_path_probes",
        "interaction_duration",
        "repeated_probing",
    }

    assert data["interpretation"]
    assert data["metric_note"]


@pytest.mark.asyncio
async def test_score_missing_profile_returns_404(async_client):
    response = await async_client.get(
        "/api/v1/scoring/profiles/99.99.99.99"
    )

    assert response.status_code == 404

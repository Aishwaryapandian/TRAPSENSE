import pytest


@pytest.mark.asyncio
async def test_root_endpoint(async_client):
    """Test that the root endpoint returns correct metadata."""
    response = await async_client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["project"] == "TRAPSENSE"
    assert data["status"] == "operational"


@pytest.mark.asyncio
async def test_health_endpoint(async_client):
    """Test the root /health endpoint."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "trapsense-backend"
    assert "version" in data
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_api_v1_health_endpoint(async_client):
    """Test the versioned /api/v1/health endpoint."""
    response = await async_client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "trapsense-backend"

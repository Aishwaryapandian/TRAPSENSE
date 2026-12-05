import pytest
from httpx import ASGITransport, AsyncClient
from app.core.database import init_db
from app.main import app
from app.services.decoys.manager import decoy_manager


@pytest.fixture(autouse=True)
async def setup_test_environment():
    """Ensure database schema is initialized and clean up running decoys after tests."""
    await init_db()
    yield
    await decoy_manager.stop_all()


@pytest.fixture
async def async_client():
    """Async test client fixture for FastAPI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

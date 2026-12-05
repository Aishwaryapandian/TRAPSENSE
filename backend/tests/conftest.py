
import base64
import hashlib

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import settings
from app.core.database import init_db
from app.main import app
from app.services.decoys.manager import decoy_manager


@pytest.fixture(autouse=True)
async def setup_test_environment():
    """Initialize database and clean up running decoys."""
    await init_db()
    yield
    await decoy_manager.stop_all()


@pytest.fixture
async def async_client():
    """Create an authenticated admin test client with CSRF protection."""

    original_username = settings.ADMIN_USERNAME
    original_password_hash = settings.ADMIN_PASSWORD_HASH

    test_username = "test-admin"
    test_password = "TestPassword123!"

    salt = b"trapsense-test-salt"
    iterations = 310000

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        test_password.encode("utf-8"),
        salt,
        iterations,
    )

    encode = lambda value: (
        base64.urlsafe_b64encode(value).decode().rstrip("=")
    )

    settings.ADMIN_USERNAME = test_username
    settings.ADMIN_PASSWORD_HASH = (
        f"pbkdf2_sha256${iterations}${encode(salt)}${encode(digest)}"
    )

    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:

            login_response = await client.post(
                "/api/v1/auth/login",
                json={
                    "username": test_username,
                    "password": test_password,
                },
            )

            assert login_response.status_code == 200, (
                f"Test admin login failed: {login_response.text}"
            )

            csrf_token = login_response.json()["csrf_token"]

            client.headers.update({
                "X-CSRF-Token": csrf_token
            })

            yield client

    finally:
        settings.ADMIN_USERNAME = original_username
        settings.ADMIN_PASSWORD_HASH = original_password_hash

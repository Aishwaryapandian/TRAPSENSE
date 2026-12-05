
import base64
import hashlib
import hmac
import secrets

from fastapi import HTTPException, Request, status

from app.core.config import settings


def verify_admin_password(password: str) -> bool:
    """Verify a password against the configured PBKDF2 hash."""
    stored = settings.ADMIN_PASSWORD_HASH

    if not stored:
        return False

    try:
        algorithm, iterations, salt_text, hash_text = stored.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        decode = lambda value: base64.urlsafe_b64decode(
            value + "=" * (-len(value) % 4)
        )

        salt = decode(salt_text)
        expected_hash = decode(hash_text)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            int(iterations),
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


async def require_admin(request: Request) -> str:
    """Require an authenticated admin session and CSRF protection."""
    username = request.session.get("username")

    if not username or not settings.ADMIN_USERNAME:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin login required.",
        )

    if not hmac.compare_digest(username, settings.ADMIN_USERNAME):
        request.session.clear()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin session.",
        )

    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        session_token = request.session.get("csrf_token", "")
        request_token = request.headers.get("X-CSRF-Token", "")

        if (
            not session_token
            or not request_token
            or not secrets.compare_digest(session_token, request_token)
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or missing CSRF token.",
            )

    return username


import secrets

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.security import verify_admin_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class LoginResponse(BaseModel):
    message: str
    username: str
    csrf_token: str


@router.post("/login", response_model=LoginResponse)
async def login(data: LoginRequest, request: Request):
    if not settings.ADMIN_USERNAME or not settings.ADMIN_PASSWORD_HASH:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin authentication is not configured.",
        )

    username_ok = secrets.compare_digest(
        data.username, settings.ADMIN_USERNAME
    )
    password_ok = verify_admin_password(data.password)

    if not username_ok or not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    request.session.clear()

    csrf_token = secrets.token_urlsafe(32)

    request.session["username"] = settings.ADMIN_USERNAME
    request.session["csrf_token"] = csrf_token

    return LoginResponse(
        message="Login successful.",
        username=settings.ADMIN_USERNAME,
        csrf_token=csrf_token,
    )


@router.get("/me")
async def current_admin(request: Request):
    username = request.session.get("username")

    if not username or not secrets.compare_digest(
        username, settings.ADMIN_USERNAME
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login required.",
        )

    return {"authenticated": True, "username": username}


@router.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out successfully."}

from datetime import timedelta

from pydantic import BaseModel, EmailStr, Field


class SessionContext(BaseModel):
    """Request metadata captured at login/refresh for session tracking."""

    device_info: str | None = None
    ip_address: str | None = None


class RefreshTokenCreate(BaseModel):
    """All data needed to persist a new refresh token row."""

    jti: str
    user_id: int
    expires_delta: timedelta
    session: SessionContext = SessionContext()


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_-]+$")
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MessageResponse(BaseModel):
    message: str

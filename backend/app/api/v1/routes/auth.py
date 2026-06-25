import jwt
from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import UnauthorizedError
from app.core.security import decode_refresh_token
from app.models.user import User
from app.schemas.auth import (
    AuthResponse,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    SessionContext,
)
from app.schemas.user import UserResponse
from app.services.auth_service import (
    authenticate_user,
    create_token_pair,
    refresh_tokens,
    register_user,
    revoke_refresh_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE_KEY = "refresh_token"


def _set_refresh_cookie(response: Response, refresh_jwt: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE_KEY,
        value=refresh_jwt,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/api/v1/auth",
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=REFRESH_COOKIE_KEY,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        path="/api/v1/auth",
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> User:
    return await register_user(db, payload)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> AuthResponse:
    user = await authenticate_user(db, payload.email, payload.password)
    if user is None:
        raise UnauthorizedError("Invalid email or password.")
    access_token, refresh_jwt = await create_token_pair(
        db,
        user,
        session=SessionContext(
            device_info=request.headers.get("User-Agent"),
            ip_address=request.client.host if request.client else None,
        ),
    )
    _set_refresh_cookie(response, refresh_jwt)
    return AuthResponse(access_token=access_token)


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh_token: str | None = Cookie(None),
) -> AuthResponse:
    if refresh_token is None:
        raise UnauthorizedError("Refresh token cookie missing.")

    try:
        token_data = decode_refresh_token(refresh_token)
    except jwt.InvalidTokenError:
        _clear_refresh_cookie(response)
        raise UnauthorizedError("Invalid refresh token.")

    jti = token_data.get("jti")
    user_id = token_data.get("sub")
    if not jti or not user_id:
        raise UnauthorizedError("Invalid refresh token.")

    access_token, new_refresh_jwt = await refresh_tokens(
        db,
        jti=jti,
        user_id=int(user_id),
        session=SessionContext(
            device_info=request.headers.get("User-Agent"),
            ip_address=request.client.host if request.client else None,
        ),
    )
    _set_refresh_cookie(response, new_refresh_jwt)
    return AuthResponse(access_token=access_token)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    response: Response,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
    refresh_token: str | None = Cookie(None),
) -> MessageResponse:
    if refresh_token:
        try:
            token_data = decode_refresh_token(refresh_token)
            jti = token_data.get("jti")
            if jti:
                await revoke_refresh_token(db, jti)
        except jwt.InvalidTokenError:
            pass  # token already invalid — just clear the cookie

    _clear_refresh_cookie(response)
    return MessageResponse(message="Logged out successfully.")

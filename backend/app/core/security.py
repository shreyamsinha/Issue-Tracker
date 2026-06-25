import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from app.core.config import settings

ALGORITHM = "HS256"
ACCESS_TOKEN_TYPE = "access"  # nosec B105
REFRESH_TOKEN_TYPE = "refresh"  # nosec B105


# ---------------------------------------------------------------------------
# Password hashing  (bcrypt directly — no passlib wrapper)
# ---------------------------------------------------------------------------


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------


def _build_claims(
    *,
    sub: str,
    token_type: str,
    expires_delta: timedelta,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    claims: dict[str, Any] = {
        "sub": sub,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra:
        claims.update(extra)
    return claims


def create_access_token(
    subject: int | str,
    expires_delta: timedelta | None = None,
) -> str:
    delta = expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    claims = _build_claims(
        sub=str(subject),
        token_type=ACCESS_TOKEN_TYPE,
        expires_delta=delta,
    )
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(
    subject: int | str,
    jti: str | None = None,
    expires_delta: timedelta | None = None,
) -> tuple[str, str]:
    """Return (encoded_jwt, jti).

    The jti is embedded in the JWT **and** must be persisted in the
    refresh_tokens table so it can be looked up / revoked later.
    """
    jti = jti or uuid.uuid4().hex
    delta = expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    claims = _build_claims(
        sub=str(subject),
        token_type=REFRESH_TOKEN_TYPE,
        expires_delta=delta,
        extra={"jti": jti},
    )
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=ALGORITHM), jti


def decode_token(token: str) -> dict[str, Any]:
    """Decode and verify a JWT (internal helper).

    Raises jwt.ExpiredSignatureError  – token expired
    Raises jwt.InvalidTokenError      – any other validation failure
    """
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[ALGORITHM],
        options={"require": ["sub", "type", "exp", "iat"]},
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and verify an access JWT.

    Raises jwt.InvalidTokenError if token is invalid or not an access token.
    """
    payload = decode_token(token)
    if payload.get("type") != ACCESS_TOKEN_TYPE:
        raise jwt.InvalidTokenError("Token is not an access token.")
    return payload


def decode_refresh_token(token: str) -> dict[str, Any]:
    """Decode and verify a refresh JWT.

    Raises jwt.InvalidTokenError if token is invalid or not a refresh token.
    """
    payload = decode_token(token)
    if payload.get("type") != REFRESH_TOKEN_TYPE:
        raise jwt.InvalidTokenError("Token is not a refresh token.")
    return payload

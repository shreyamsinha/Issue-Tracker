from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken
from app.schemas.auth import RefreshTokenCreate


async def create(
    db: AsyncSession,
    token_data: RefreshTokenCreate,
) -> RefreshToken:
    """Persist a new refresh token row."""
    token = RefreshToken(
        jti=token_data.jti,
        user_id=token_data.user_id,
        device_info=token_data.session.device_info,
        ip_address=token_data.session.ip_address,
        expires_at=datetime.now(timezone.utc) + token_data.expires_delta,
    )
    db.add(token)
    return token


async def get_by_jti_and_user(
    db: AsyncSession,
    jti: str,
    user_id: int,
) -> RefreshToken | None:
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.jti == jti,
            RefreshToken.user_id == user_id,
        )
    )
    return result.scalar_one_or_none()


async def get_active_token_ids(db: AsyncSession, user_id: int) -> list[int]:
    result = await db.execute(
        select(RefreshToken.id)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked == False,  # noqa: E712
        )
        .order_by(RefreshToken.created_at.asc())
    )
    return list(result.scalars().all())


async def revoke_by_ids(db: AsyncSession, token_ids: list[int]) -> None:
    if not token_ids:
        return
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.id.in_(token_ids))
        .values(is_revoked=True)
    )


async def revoke_by_jti(db: AsyncSession, jti: str) -> None:
    await db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.jti == jti,
            RefreshToken.is_revoked == False,  # noqa: E712
        )
        .values(is_revoked=True)
    )

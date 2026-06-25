"""
Unit tests for auth service — register, authenticate, and token operations.

Uses mocks for the repository layer to test business logic in isolation.
"""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.exceptions import ConflictError, UnauthorizedError
from app.models.user import User
from app.schemas.auth import SessionContext
from app.services import auth_service

# ── Helpers ──────────────────────────────────────────────────────────────


def _make_user(user_id: int = 1) -> User:
    user = User(
        id=user_id,
        username=f"user{user_id}",
        email=f"user{user_id}@test.com",
        hashed_password="$2b$12$fakehashvalue",
    )
    return user


def _make_db_token(
    *, is_revoked: bool = False, expires_future: bool = True
) -> MagicMock:
    """Build a mock refresh token DB record."""
    token = MagicMock()
    token.is_revoked = is_revoked
    token.expires_at = (
        datetime.now(timezone.utc) + timedelta(days=7)
        if expires_future
        else datetime.now(timezone.utc) - timedelta(seconds=1)
    )
    return token


# ── Register User ─────────────────────────────────────────────────────────


class TestRegisterUser:
    @pytest.mark.asyncio
    @patch("app.services.auth_service.user_repo")
    async def test_register_success(self, mock_user_repo):
        mock_user_repo.get_by_email = AsyncMock(return_value=None)
        mock_user_repo.get_by_username = AsyncMock(return_value=None)
        new_user = _make_user()
        mock_user_repo.create = AsyncMock(return_value=new_user)

        db = AsyncMock()
        payload = MagicMock(
            email="alice@test.com", username="alice", password="password123"
        )

        result = await auth_service.register_user(db, payload)

        mock_user_repo.create.assert_called_once()
        assert result == new_user

    @pytest.mark.asyncio
    @patch("app.services.auth_service.user_repo")
    async def test_register_duplicate_email(self, mock_user_repo):
        mock_user_repo.get_by_email = AsyncMock(return_value=_make_user())
        mock_user_repo.get_by_username = AsyncMock(return_value=None)
        mock_user_repo.create = AsyncMock()

        db = AsyncMock()
        payload = MagicMock(email="dup@test.com", username="alice", password="pass1234")

        with pytest.raises(ConflictError):
            await auth_service.register_user(db, payload)

        mock_user_repo.create.assert_not_called()

    @pytest.mark.asyncio
    @patch("app.services.auth_service.user_repo")
    async def test_register_duplicate_username(self, mock_user_repo):
        mock_user_repo.get_by_email = AsyncMock(return_value=None)
        mock_user_repo.get_by_username = AsyncMock(return_value=_make_user())
        mock_user_repo.create = AsyncMock()

        db = AsyncMock()
        payload = MagicMock(email="new@test.com", username="taken", password="pass1234")

        with pytest.raises(ConflictError):
            await auth_service.register_user(db, payload)

        mock_user_repo.create.assert_not_called()


# ── Authenticate User ─────────────────────────────────────────────────────


class TestAuthenticateUser:
    @pytest.mark.asyncio
    @patch("app.services.auth_service.verify_password")
    @patch("app.services.auth_service.user_repo")
    async def test_authenticate_valid_credentials(self, mock_user_repo, mock_verify):
        user = _make_user()
        mock_user_repo.get_by_email = AsyncMock(return_value=user)
        mock_verify.return_value = True

        db = AsyncMock()
        result = await auth_service.authenticate_user(db, "user1@test.com", "correct")

        assert result == user
        mock_verify.assert_called_once_with("correct", user.hashed_password)

    @pytest.mark.asyncio
    @patch("app.services.auth_service.verify_password")
    @patch("app.services.auth_service.user_repo")
    async def test_authenticate_wrong_password(self, mock_user_repo, mock_verify):
        user = _make_user()
        mock_user_repo.get_by_email = AsyncMock(return_value=user)
        mock_verify.return_value = False

        db = AsyncMock()
        result = await auth_service.authenticate_user(db, "user1@test.com", "wrong")

        assert result is None

    @pytest.mark.asyncio
    @patch("app.services.auth_service.verify_password")
    @patch("app.services.auth_service.user_repo")
    async def test_authenticate_nonexistent_user_uses_dummy_hash(
        self, mock_user_repo, mock_verify
    ):
        """verify_password must be called even when user doesn't exist.

        Ensures constant-time behaviour to prevent timing attacks.
        """
        mock_user_repo.get_by_email = AsyncMock(return_value=None)
        mock_verify.return_value = False

        db = AsyncMock()
        result = await auth_service.authenticate_user(db, "ghost@test.com", "anything")

        assert result is None
        mock_verify.assert_called_once_with("anything", auth_service.DUMMY_HASH)


# ── Create Token Pair ─────────────────────────────────────────────────────


class TestCreateTokenPair:
    @pytest.mark.asyncio
    @patch("app.services.auth_service.settings")
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_creates_access_and_refresh_tokens(self, mock_rt_repo, mock_settings):
        mock_settings.MAX_SESSIONS_PER_USER = 5
        mock_settings.REFRESH_TOKEN_EXPIRE_DAYS = 7
        mock_rt_repo.get_active_token_ids = AsyncMock(return_value=[1, 2])
        mock_rt_repo.create = AsyncMock()

        db = AsyncMock()
        user = _make_user()

        access_token, refresh_jwt = await auth_service.create_token_pair(
            db, user, session=SessionContext()
        )

        assert isinstance(access_token, str)
        assert isinstance(refresh_jwt, str)
        mock_rt_repo.create.assert_called_once()
        db.commit.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.auth_service.settings")
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_revokes_oldest_when_session_limit_reached(
        self, mock_rt_repo, mock_settings
    ):
        mock_settings.MAX_SESSIONS_PER_USER = 3
        mock_settings.REFRESH_TOKEN_EXPIRE_DAYS = 7
        # Exactly at limit: [10, 20, 30] — index 2 onwards gets revoked
        mock_rt_repo.get_active_token_ids = AsyncMock(return_value=[10, 20, 30])
        mock_rt_repo.revoke_by_ids = AsyncMock()
        mock_rt_repo.create = AsyncMock()

        db = AsyncMock()
        user = _make_user()

        await auth_service.create_token_pair(db, user, session=SessionContext())

        mock_rt_repo.revoke_by_ids.assert_called_once_with(db, [30])

    @pytest.mark.asyncio
    @patch("app.services.auth_service.settings")
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_no_revocation_when_under_limit(self, mock_rt_repo, mock_settings):
        mock_settings.MAX_SESSIONS_PER_USER = 5
        mock_settings.REFRESH_TOKEN_EXPIRE_DAYS = 7
        mock_rt_repo.get_active_token_ids = AsyncMock(return_value=[1, 2])
        mock_rt_repo.revoke_by_ids = AsyncMock()
        mock_rt_repo.create = AsyncMock()

        db = AsyncMock()
        user = _make_user()

        await auth_service.create_token_pair(db, user, session=SessionContext())

        mock_rt_repo.revoke_by_ids.assert_not_called()


# ── Refresh Tokens ────────────────────────────────────────────────────────


class TestRefreshTokens:
    @pytest.mark.asyncio
    @patch("app.services.auth_service.settings")
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_refresh_success_rotates_token(self, mock_rt_repo, mock_settings):
        mock_settings.REFRESH_TOKEN_EXPIRE_DAYS = 7
        db_token = _make_db_token()
        mock_rt_repo.get_by_jti_and_user = AsyncMock(return_value=db_token)
        mock_rt_repo.create = AsyncMock()

        db = AsyncMock()
        access, refresh = await auth_service.refresh_tokens(
            db, "old-jti", user_id=1, session=SessionContext()
        )

        assert isinstance(access, str)
        assert isinstance(refresh, str)
        assert db_token.is_revoked is True
        mock_rt_repo.create.assert_called_once()
        db.commit.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_refresh_revoked_token_rejected(self, mock_rt_repo):
        mock_rt_repo.get_by_jti_and_user = AsyncMock(
            return_value=_make_db_token(is_revoked=True)
        )

        db = AsyncMock()
        with pytest.raises(UnauthorizedError):
            await auth_service.refresh_tokens(
                db, "revoked-jti", user_id=1, session=SessionContext()
            )

    @pytest.mark.asyncio
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_refresh_nonexistent_token_rejected(self, mock_rt_repo):
        mock_rt_repo.get_by_jti_and_user = AsyncMock(return_value=None)

        db = AsyncMock()
        with pytest.raises(UnauthorizedError):
            await auth_service.refresh_tokens(
                db, "missing-jti", user_id=1, session=SessionContext()
            )

    @pytest.mark.asyncio
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_refresh_expired_token_rejected(self, mock_rt_repo):
        mock_rt_repo.get_by_jti_and_user = AsyncMock(
            return_value=_make_db_token(expires_future=False)
        )

        db = AsyncMock()
        with pytest.raises(UnauthorizedError):
            await auth_service.refresh_tokens(
                db, "expired-jti", user_id=1, session=SessionContext()
            )


# ── Revoke Refresh Token ──────────────────────────────────────────────────


class TestRevokeRefreshToken:
    @pytest.mark.asyncio
    @patch("app.services.auth_service.refresh_token_repo")
    async def test_revoke_calls_repo_and_commits(self, mock_rt_repo):
        mock_rt_repo.revoke_by_jti = AsyncMock()

        db = AsyncMock()
        await auth_service.revoke_refresh_token(db, "some-jti")

        mock_rt_repo.revoke_by_jti.assert_called_once_with(db, "some-jti")
        db.commit.assert_called_once()

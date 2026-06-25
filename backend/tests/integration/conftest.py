"""
Integration test fixtures.

Spins up a real async Postgres connection (via docker-compose.test.yml locally,
or GitLab CI services in CI). Tables are created once per session and each test
gets a clean slate via TRUNCATE after completion.
"""

import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.database_base import Base
from app.core.db import get_db
from app.main import app

# ── Database URL ─────────────────────────────────────────────────────────────
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://test_user:test_pass@localhost:5435/issue_tracker_test",
)


@pytest.fixture(scope="session")
def event_loop_policy():
    """Use default event loop policy for the whole test session."""
    import asyncio

    return asyncio.DefaultEventLoopPolicy()


# ── Function-scoped engine + session factory ─────────────────────────────────
@pytest_asyncio.fixture
async def _db_engine():
    """Create engine per test to avoid event loop issues."""
    eng = create_async_engine(TEST_DATABASE_URL, echo=False)
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture(autouse=True)
async def _setup_and_clean(_db_engine):
    """Create tables before test, truncate after."""
    import app.models.comment  # noqa: F401
    import app.models.issue  # noqa: F401
    import app.models.refresh_token  # noqa: F401
    import app.models.user  # noqa: F401

    async with _db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _db_engine.begin() as conn:
        await conn.execute(
            text(
                "TRUNCATE comments, refresh_tokens, issues, users "
                "RESTART IDENTITY CASCADE"
            )
        )


@pytest_asyncio.fixture
async def client(
    _db_engine: "AsyncEngine",
) -> AsyncGenerator[AsyncClient, None]:
    """HTTPX async client with DB dependency overridden."""
    session_factory = async_sessionmaker(
        bind=_db_engine, class_=AsyncSession, expire_on_commit=False
    )

    async def _override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = _override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac

    app.dependency_overrides.clear()


# ── Auth helper fixtures ─────────────────────────────────────────────────────

USER_A = {
    "email": "alice@test.com",
    "username": "alice",
    "password": "StrongPass1!",
}
USER_B = {
    "email": "bob@test.com",
    "username": "bob",
    "password": "StrongPass2!",
}
USER_C = {
    "email": "charlie@test.com",
    "username": "charlie",
    "password": "StrongPass3!",
}


async def _register_and_login(
    client: AsyncClient, user: dict[str, str]
) -> dict[str, object]:
    """Register a user and login, return access_token + cookies."""
    await client.post("/api/v1/auth/register", json=user)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": user["email"], "password": user["password"]},
    )
    data = resp.json()
    return {
        "access_token": data["access_token"],
        "cookies": resp.cookies,
        "user": user,
    }


@pytest_asyncio.fixture
async def user_a(client: AsyncClient) -> dict[str, object]:
    """Registered + logged-in user A (alice)."""
    return await _register_and_login(client, USER_A)


@pytest_asyncio.fixture
async def user_b(client: AsyncClient) -> dict[str, object]:
    """Registered + logged-in user B (bob)."""
    return await _register_and_login(client, USER_B)


@pytest_asyncio.fixture
async def user_c(client: AsyncClient) -> dict[str, object]:
    """Registered + logged-in user C (charlie)."""
    return await _register_and_login(client, USER_C)


def auth_headers(user_fixture: dict[str, object]) -> dict[str, str]:
    """Build Authorization header from a user fixture."""
    return {"Authorization": f"Bearer {user_fixture['access_token']}"}

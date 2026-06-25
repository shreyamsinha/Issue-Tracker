"""Integration tests for auth endpoints (register, login, refresh, logout).

Tests the full cookie-based refresh token flow.
"""

import pytest  # noqa: I001


# ── Registration ─────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_register_success(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "new@test.com",
            "username": "newuser",
            "password": "ValidPass1!",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@test.com"
    assert data["username"] == "newuser"
    assert "id" in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    payload = {
        "email": "dup@test.com",
        "username": "dup1",
        "password": "ValidPass1!",
    }
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@test.com",
            "username": "dup2",
            "password": "ValidPass1!",
        },
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_register_duplicate_username(client):
    payload = {
        "email": "one@test.com",
        "username": "samename",
        "password": "ValidPass1!",
    }
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "two@test.com",
            "username": "samename",
            "password": "ValidPass1!",
        },
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_register_invalid_email(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "not-an-email",
            "username": "valid",
            "password": "ValidPass1!",
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_short_password(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "short@test.com",
            "username": "shortpw",
            "password": "Ab1!",
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_username(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "bad@test.com",
            "username": "a",  # too short (min 3)
            "password": "ValidPass1!",
        },
    )
    assert resp.status_code == 422


# ── Login ────────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "login@test.com",
            "username": "loginuser",
            "password": "ValidPass1!",
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "login@test.com", "password": "ValidPass1!"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    # Refresh token should be set as httpOnly cookie
    assert "refresh_token" in resp.cookies


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrong@test.com",
            "username": "wrongpw",
            "password": "ValidPass1!",
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "wrong@test.com", "password": "BadPassword!"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "ghost@test.com", "password": "Whatever1!"},
    )
    assert resp.status_code == 401


# ── Refresh (cookie-based flow) ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_refresh_token_flow(client):
    """Full cookie-based refresh: login → refresh → get new access token."""
    # Register + login
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "refresh@test.com",
            "username": "refreshuser",
            "password": "ValidPass1!",
        },
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "refresh@test.com", "password": "ValidPass1!"},
    )
    assert "refresh_token" in login_resp.cookies

    # Use the cookie to refresh
    client.cookies.set(
        "refresh_token",
        login_resp.cookies["refresh_token"],
        domain="testserver",
    )
    refresh_resp = await client.post("/api/v1/auth/refresh")
    assert refresh_resp.status_code == 200
    new_access = refresh_resp.json()["access_token"]
    assert new_access  # valid token returned
    # New refresh cookie issued (rotation)
    assert "refresh_token" in refresh_resp.cookies


@pytest.mark.asyncio
async def test_refresh_without_cookie(client):
    resp = await client.post("/api/v1/auth/refresh")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_with_invalid_cookie(client):
    client.cookies.set("refresh_token", "invalid.jwt.token", domain="testserver")
    resp = await client.post("/api/v1/auth/refresh")
    assert resp.status_code == 401


# ── Logout ───────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_logout(client):
    # Register + login
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "logout@test.com",
            "username": "logoutuser",
            "password": "ValidPass1!",
        },
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "logout@test.com", "password": "ValidPass1!"},
    )
    access = login_resp.json()["access_token"]
    client.cookies.set(
        "refresh_token",
        login_resp.cookies["refresh_token"],
        domain="testserver",
    )

    # Logout
    resp = await client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {access}"},
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "Logged out successfully."

    # Old refresh token should be revoked — refresh should fail
    refresh_resp = await client.post("/api/v1/auth/refresh")
    assert refresh_resp.status_code == 401


@pytest.mark.asyncio
async def test_logout_requires_auth(client):
    resp = await client.post("/api/v1/auth/logout")
    assert resp.status_code in (401, 403)

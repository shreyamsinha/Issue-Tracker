"""Integration tests for user endpoints."""

import pytest

from tests.integration.conftest import auth_headers


@pytest.mark.asyncio
async def test_get_current_user(client, user_a):
    resp = await client.get("/api/v1/users/me", headers=auth_headers(user_a))
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "alice@test.com"
    assert data["username"] == "alice"
    assert "id" in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_get_me_requires_auth(client):
    resp = await client.get("/api/v1/users/me")
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_list_users(client, user_a, user_b):
    resp = await client.get("/api/v1/users", headers=auth_headers(user_a))
    assert resp.status_code == 200
    data = resp.json()
    usernames = [u["username"] for u in data]
    assert "alice" in usernames
    assert "bob" in usernames


@pytest.mark.asyncio
async def test_list_users_requires_auth(client):
    resp = await client.get("/api/v1/users")
    assert resp.status_code in (401, 403)

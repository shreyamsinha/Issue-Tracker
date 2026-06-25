"""Integration tests for comment endpoints."""

import pytest  # noqa: I001

from tests.integration.conftest import auth_headers


# ── Create Comment ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_create_comment(client, user_a, user_b):
    """Any authenticated user can comment on any open issue."""
    # Alice creates issue
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Commentable"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    # Bob comments
    resp = await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "Looks good!"},
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["content"] == "Looks good!"
    assert data["user"]["username"] == "bob"
    assert data["issue_id"] == issue_id


@pytest.mark.asyncio
async def test_create_comment_requires_auth(client, user_a):
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Issue"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    resp = await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "No auth"},
    )
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_cannot_comment_on_closed_issue(client, user_a, user_b, user_c):
    """Comments are forbidden on closed issues."""
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Will close"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    # Close the issue
    bob_me = await client.get("/api/v1/users/me", headers=auth_headers(user_b))
    bob_id = bob_me.json()["id"]
    charlie_me = await client.get("/api/v1/users/me", headers=auth_headers(user_c))
    charlie_id = charlie_me.json()["id"]

    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"assignee_id": bob_id, "reviewer_id": charlie_id},
        headers=auth_headers(user_a),
    )
    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "in_progress"},
        headers=auth_headers(user_b),
    )
    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "in_review"},
        headers=auth_headers(user_b),
    )
    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "closed"},
        headers=auth_headers(user_c),
    )

    # Try to comment
    resp = await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "Too late"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_comment_on_nonexistent_issue(client, user_a):
    resp = await client.post(
        "/api/v1/issues/99999/comments",
        json={"content": "Ghost"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 404


# ── List Comments ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_list_comments(client, user_a, user_b):
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "With comments"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "First"},
        headers=auth_headers(user_a),
    )
    await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "Second"},
        headers=auth_headers(user_b),
    )

    resp = await client.get(f"/api/v1/issues/{issue_id}/comments")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


# ── Delete Comment ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_delete_own_comment(client, user_a):
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Del comment"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    comment_resp = await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "To delete"},
        headers=auth_headers(user_a),
    )
    comment_id = comment_resp.json()["id"]

    resp = await client.delete(
        f"/api/v1/comments/{comment_id}",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_cannot_delete_others_comment(client, user_a, user_b):
    issue_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Perm test"},
        headers=auth_headers(user_a),
    )
    issue_id = issue_resp.json()["id"]

    comment_resp = await client.post(
        f"/api/v1/issues/{issue_id}/comments",
        json={"content": "Alice's comment"},
        headers=auth_headers(user_a),
    )
    comment_id = comment_resp.json()["id"]

    # Bob tries to delete Alice's comment
    resp = await client.delete(
        f"/api/v1/comments/{comment_id}",
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 403

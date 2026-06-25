"""Integration tests for issue endpoints.

Covers CRUD, filtering, pagination, RBAC, and status transitions.
"""

import pytest  # noqa: I001

from tests.integration.conftest import auth_headers


# ── Create Issue ─────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_create_issue(client, user_a):
    resp = await client.post(
        "/api/v1/issues",
        json={"title": "Bug report", "description": "Something broke"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Bug report"
    assert data["status"] == "open"
    assert data["priority"] == "medium"
    assert data["owner"]["username"] == "alice"


@pytest.mark.asyncio
async def test_create_issue_requires_auth(client):
    resp = await client.post(
        "/api/v1/issues",
        json={"title": "No auth"},
    )
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_create_issue_validation(client, user_a):
    # Empty title
    resp = await client.post(
        "/api/v1/issues",
        json={"title": ""},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 422


# ── Get Issue ────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_issue(client, user_a):
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Get me"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.get(
        f"/api/v1/issues/{issue_id}",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Get me"


@pytest.mark.asyncio
async def test_get_issue_not_found(client, user_a):
    resp = await client.get(
        "/api/v1/issues/99999",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 404


# ── List Issues (filtering + pagination) ─────────────────────────────────────


@pytest.mark.asyncio
async def test_list_issues_pagination(client, user_a):
    # Create 5 issues
    for i in range(5):
        await client.post(
            "/api/v1/issues",
            json={"title": f"Issue {i}"},
            headers=auth_headers(user_a),
        )

    resp = await client.get(
        "/api/v1/issues?limit=2&offset=0",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2
    assert data["total"] >= 5
    assert data["limit"] == 2
    assert data["offset"] == 0


@pytest.mark.asyncio
async def test_list_issues_filter_by_priority(client, user_a):
    await client.post(
        "/api/v1/issues",
        json={"title": "High bug", "priority": "high"},
        headers=auth_headers(user_a),
    )
    await client.post(
        "/api/v1/issues",
        json={"title": "Low bug", "priority": "low"},
        headers=auth_headers(user_a),
    )

    resp = await client.get(
        "/api/v1/issues?priority=high",
        headers=auth_headers(user_a),
    )
    data = resp.json()
    assert all(i["priority"] == "high" for i in data["items"])


@pytest.mark.asyncio
async def test_list_issues_search(client, user_a):
    await client.post(
        "/api/v1/issues",
        json={"title": "Unique search term XYZ"},
        headers=auth_headers(user_a),
    )

    resp = await client.get(
        "/api/v1/issues?q=XYZ",
        headers=auth_headers(user_a),
    )
    data = resp.json()
    assert data["total"] >= 1
    assert any("XYZ" in i["title"] for i in data["items"])


# ── Update Issue (RBAC) ──────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_owner_can_edit_title(client, user_a):
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Original"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"title": "Updated"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated"


@pytest.mark.asyncio
async def test_non_owner_cannot_edit_title(client, user_a, user_b):
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Alice's issue"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"title": "Bob hacks"},
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_self_assign_as_assignee(client, user_a, user_b):
    """Any user can self-assign as assignee."""
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Need help"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    # Get user_b's id
    me_resp = await client.get("/api/v1/users/me", headers=auth_headers(user_b))
    bob_id = me_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"assignee_id": bob_id},
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 200

    # Verify via GET (update response may not eagerly load relationships)
    get_resp = await client.get(
        f"/api/v1/issues/{issue_id}",
        headers=auth_headers(user_b),
    )
    assert get_resp.json()["assignee"]["id"] == bob_id


# ── Status Transitions ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_status_flow_open_to_closed(client, user_a, user_b, user_c):
    """Full lifecycle: open → in_progress → in_review → closed."""
    # Alice creates issue
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Lifecycle test"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    # Get user IDs
    bob_me = await client.get("/api/v1/users/me", headers=auth_headers(user_b))
    bob_id = bob_me.json()["id"]
    charlie_me = await client.get("/api/v1/users/me", headers=auth_headers(user_c))
    charlie_id = charlie_me.json()["id"]

    # Alice assigns bob + charlie as reviewer
    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"assignee_id": bob_id, "reviewer_id": charlie_id},
        headers=auth_headers(user_a),
    )

    # Bob (assignee) moves open → in_progress
    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "in_progress"},
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_progress"

    # Bob (assignee) moves in_progress → in_review
    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "in_review"},
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_review"

    # Charlie (reviewer) moves in_review → closed
    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "closed"},
        headers=auth_headers(user_c),
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "closed"


@pytest.mark.asyncio
async def test_invalid_transition_rejected(client, user_a):
    """Cannot go open → closed directly."""
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Bad transition"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "closed"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_non_assignee_cannot_transition(client, user_a, user_b):
    """Only assignee can move open → in_progress."""
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Transition perm"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    # Bob self-assigns
    bob_me = await client.get("/api/v1/users/me", headers=auth_headers(user_b))
    bob_id = bob_me.json()["id"]
    await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"assignee_id": bob_id},
        headers=auth_headers(user_b),
    )

    # Alice (not assignee) tries to transition
    resp = await client.patch(
        f"/api/v1/issues/{issue_id}",
        json={"status": "in_progress"},
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 403


# ── Delete Issue ─────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_delete_closed_issue(client, user_a, user_b, user_c):
    """Owner can delete a closed issue."""
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Delete me"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    # Setup: assign + review + close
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

    # Delete
    resp = await client.delete(
        f"/api/v1/issues/{issue_id}",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_cannot_delete_open_issue(client, user_a):
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Still open"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.delete(
        f"/api/v1/issues/{issue_id}",
        headers=auth_headers(user_a),
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_non_owner_cannot_delete(client, user_a, user_b):
    create_resp = await client.post(
        "/api/v1/issues",
        json={"title": "Not yours"},
        headers=auth_headers(user_a),
    )
    issue_id = create_resp.json()["id"]

    resp = await client.delete(
        f"/api/v1/issues/{issue_id}",
        headers=auth_headers(user_b),
    )
    assert resp.status_code == 403

"""
Unit tests for issue service — status transitions + permissions.

Uses mocks for the repository layer to test business logic in isolation.
"""

from unittest.mock import AsyncMock, patch

import pytest

from app.core.exceptions import AppError
from app.models.issue import Issue, IssuePriority, IssueStatus
from app.schemas.issue import IssueCreate, IssueUpdate
from app.services import issue_service

# ── Helpers ──────────────────────────────────────────────────────────────


def _make_issue(
    *,
    owner_id: int = 1,
    assignee_id: int | None = 2,
    reviewer_id: int | None = 3,
    status: IssueStatus = IssueStatus.OPEN,
) -> Issue:
    """Create a fake Issue object for testing."""
    issue = Issue(
        id=100,
        title="Test issue",
        description="desc",
        status=status,
        priority=IssuePriority.MEDIUM,
        owner_id=owner_id,
        assignee_id=assignee_id,
        reviewer_id=reviewer_id,
    )
    return issue


# ── Valid Status Transitions ─────────────────────────────────────────────


class TestValidTransitions:
    """All 5 valid status transitions succeed when performed by authorized user."""

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_open_to_in_progress_by_assignee(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, assignee_id=2)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=2)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.IN_PROGRESS

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_in_progress_to_in_review_by_assignee(self, mock_repo):
        issue = _make_issue(
            status=IssueStatus.IN_PROGRESS, assignee_id=2, reviewer_id=3
        )
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.IN_REVIEW)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=2)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.IN_REVIEW

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_in_review_to_closed_by_reviewer(self, mock_repo):
        issue = _make_issue(status=IssueStatus.IN_REVIEW, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.CLOSED)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=3)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.CLOSED

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_in_review_to_in_progress_by_reviewer(self, mock_repo):
        issue = _make_issue(status=IssueStatus.IN_REVIEW, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=3)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.IN_PROGRESS

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_closed_to_in_progress_by_owner(self, mock_repo):
        issue = _make_issue(status=IssueStatus.CLOSED, owner_id=1, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=1)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.IN_PROGRESS

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_closed_to_in_progress_by_reviewer(self, mock_repo):
        issue = _make_issue(status=IssueStatus.CLOSED, owner_id=1, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)
        db = AsyncMock()

        await issue_service.update_issue(db, 100, data, current_user_id=3)

        mock_repo.update.assert_called_once()
        update_data = mock_repo.update.call_args[0][2]
        assert update_data["status"] == IssueStatus.IN_PROGRESS


# ── Invalid Status Transitions ───────────────────────────────────────────


class TestInvalidTransitions:
    """Invalid transitions and unauthorized attempts are rejected."""

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_update_issue_not_found(self, mock_repo):
        mock_repo.get_by_id = AsyncMock(return_value=None)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 999, data, current_user_id=1)
        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_invalid_transition_open_to_in_review(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, assignee_id=2)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.IN_REVIEW)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=2)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_invalid_transition_open_to_closed(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.CLOSED)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=1)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_assignee_cannot_transition_open_to_in_progress(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, assignee_id=2)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.IN_PROGRESS)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=99)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_reviewer_cannot_close(self, mock_repo):
        issue = _make_issue(status=IssueStatus.IN_REVIEW, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.CLOSED)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=99)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_in_progress_to_in_review_without_reviewer(self, mock_repo):
        issue = _make_issue(
            status=IssueStatus.IN_PROGRESS, assignee_id=2, reviewer_id=None
        )
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(status=IssueStatus.IN_REVIEW)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=2)
        assert exc_info.value.status_code == 400


# ── Field Edit Permissions ───────────────────────────────────────────────


class TestFieldEditPermissions:
    """Only the owner can edit title, description, priority."""

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_owner_cannot_edit_title(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(title="Hacked title")

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=99)
        assert exc_info.value.status_code == 403
        assert "owner" in exc_info.value.message.lower()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_owner_can_edit_title(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(title="New title")

        await issue_service.update_issue(db, 100, data, current_user_id=1)
        mock_repo.update.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_owner_cannot_edit_priority(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(priority=IssuePriority.HIGH)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=99)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_assignee_can_unassign_themselves(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1, assignee_id=2)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.update = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(assignee_id=None)

        await issue_service.update_issue(db, 100, data, current_user_id=2)
        mock_repo.update.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_owner_non_self_cannot_change_reviewer(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1, reviewer_id=3)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(reviewer_id=5)

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=99)
        assert exc_info.value.status_code == 403
        assert "reviewer" in exc_info.value.message.lower()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_closed_issue_rejects_field_edits(self, mock_repo):
        issue = _make_issue(status=IssueStatus.CLOSED, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        data = IssueUpdate(title="Try edit closed")

        with pytest.raises(AppError) as exc_info:
            await issue_service.update_issue(db, 100, data, current_user_id=1)
        assert exc_info.value.status_code == 403
        assert "closed" in exc_info.value.message.lower()


# ── Delete Guards ────────────────────────────────────────────────────────


class TestDeleteGuards:
    """Delete is owner-only and only on closed issues."""

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_delete_issue_not_found(self, mock_repo):
        mock_repo.get_by_id = AsyncMock(return_value=None)
        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await issue_service.delete_issue(db, 999, current_user_id=1)
        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_cannot_delete_in_progress_issue(self, mock_repo):
        issue = _make_issue(status=IssueStatus.IN_PROGRESS, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await issue_service.delete_issue(db, 100, current_user_id=1)
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_non_owner_cannot_delete(self, mock_repo):
        issue = _make_issue(status=IssueStatus.CLOSED, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await issue_service.delete_issue(db, 100, current_user_id=99)
        assert exc_info.value.status_code == 403
        assert "owner" in exc_info.value.message.lower()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_cannot_delete_non_closed_issue(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await issue_service.delete_issue(db, 100, current_user_id=1)
        assert exc_info.value.status_code == 403
        assert "closed" in exc_info.value.message.lower()

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_owner_can_delete_closed_issue(self, mock_repo):
        issue = _make_issue(status=IssueStatus.CLOSED, owner_id=1)
        mock_repo.get_by_id = AsyncMock(return_value=issue)
        mock_repo.delete = AsyncMock()
        db = AsyncMock()

        await issue_service.delete_issue(db, 100, current_user_id=1)
        mock_repo.delete.assert_called_once_with(db, issue)


# ── Create Issue ─────────────────────────────────────────────────────────


class TestCreateIssue:
    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_create_issue_sets_owner_and_open_status(self, mock_repo):
        issue = _make_issue(status=IssueStatus.OPEN, owner_id=5)
        mock_repo.create = AsyncMock(return_value=issue)

        db = AsyncMock()
        data = IssueCreate(title="New bug")

        await issue_service.create_issue(db, data, current_user_id=5)

        mock_repo.create.assert_called_once()
        passed_data = mock_repo.create.call_args[0][1]
        assert passed_data["owner_id"] == 5
        assert passed_data["status"] == IssueStatus.OPEN

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_create_issue_passes_through_fields(self, mock_repo):
        issue = _make_issue()
        mock_repo.create = AsyncMock(return_value=issue)

        db = AsyncMock()
        data = IssueCreate(
            title="My issue",
            description="Details here",
            priority=IssuePriority.HIGH,
        )

        await issue_service.create_issue(db, data, current_user_id=1)

        passed_data = mock_repo.create.call_args[0][1]
        assert passed_data["title"] == "My issue"
        assert passed_data["description"] == "Details here"
        assert passed_data["priority"] == IssuePriority.HIGH


# ── Get Issue ────────────────────────────────────────────────────────────


class TestGetIssue:
    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_get_issue_found(self, mock_repo):
        issue = _make_issue()
        mock_repo.get_by_id = AsyncMock(return_value=issue)

        db = AsyncMock()
        result = await issue_service.get_issue(db, issue_id=100)

        assert result == issue
        mock_repo.get_by_id.assert_called_once_with(db, 100)

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_get_issue_not_found(self, mock_repo):
        mock_repo.get_by_id = AsyncMock(return_value=None)

        db = AsyncMock()
        with pytest.raises(AppError) as exc_info:
            await issue_service.get_issue(db, issue_id=999)
        assert exc_info.value.status_code == 404


# ── List Issues ──────────────────────────────────────────────────────────


class TestListIssues:
    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_list_issues_delegates_filters_to_repo(self, mock_repo):
        mock_repo.list_issues = AsyncMock(return_value=([], 0))

        from app.schemas.issue import IssueFilterParams

        filters = IssueFilterParams(
            status=IssueStatus.OPEN,
            priority=IssuePriority.HIGH,
            assignee_id=2,
            q="bug",
            limit=10,
            offset=5,
        )

        db = AsyncMock()
        await issue_service.list_issues(db, filters=filters)

        mock_repo.list_issues.assert_called_once_with(
            db,
            filters=filters,
        )

    @pytest.mark.asyncio
    @patch("app.services.issue_service.issue_repo")
    async def test_list_issues_returns_tuple_of_list_and_count(self, mock_repo):
        issues = [_make_issue(), _make_issue()]
        mock_repo.list_issues = AsyncMock(return_value=(issues, 2))

        from app.schemas.issue import IssueFilterParams

        db = AsyncMock()
        result_issues, count = await issue_service.list_issues(
            db, filters=IssueFilterParams()
        )

        assert result_issues == issues
        assert count == 2

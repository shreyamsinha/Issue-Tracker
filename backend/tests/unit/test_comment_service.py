"""
Unit tests for comment service — add, list, delete with permission checks.

Uses mocks for the repository layer to test business logic in isolation.
"""

from unittest.mock import AsyncMock, patch

import pydantic
import pytest

from app.core.exceptions import AppError
from app.models.comment import Comment
from app.models.issue import Issue, IssueStatus
from app.models.user import User
from app.schemas.comment import CommentCreate
from app.services import comment_service

# ── Helpers ──────────────────────────────────────────────────────────────


def _make_user(user_id: int = 1) -> User:
    user = User(
        id=user_id,
        username=f"user{user_id}",
        email=f"user{user_id}@test.com",
        hashed_password="hash",
    )
    return user


def _make_issue(status: IssueStatus = IssueStatus.OPEN) -> Issue:
    issue = Issue(
        id=10,
        title="Test",
        description="desc",
        status=status,
        owner_id=1,
    )
    return issue


def _make_comment(comment_id: int = 50, user_id: int = 1) -> Comment:
    comment = Comment(id=comment_id, content="A comment", issue_id=10, user_id=user_id)
    return comment


# ── Add Comment ──────────────────────────────────────────────────────────


class TestAddComment:
    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    @patch("app.services.comment_service.issue_repo")
    async def test_add_comment_issue_not_found(
        self, mock_issue_repo, mock_comment_repo
    ):
        user = _make_user(user_id=1)
        mock_issue_repo.get_by_id = AsyncMock(return_value=None)

        db = AsyncMock()
        data = CommentCreate(content="Hello")

        with pytest.raises(AppError) as exc_info:
            await comment_service.add_comment(db, user, issue_id=999, data=data)
        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    @patch("app.services.comment_service.issue_repo")
    async def test_add_comment_to_open_issue(self, mock_issue_repo, mock_comment_repo):
        issue = _make_issue(status=IssueStatus.OPEN)
        user = _make_user(user_id=1)
        comment = _make_comment(user_id=1)

        mock_issue_repo.get_by_id = AsyncMock(return_value=issue)
        mock_comment_repo.create = AsyncMock(return_value=comment)

        db = AsyncMock()
        data = CommentCreate(content="Hello")

        result = await comment_service.add_comment(db, user, issue_id=10, data=data)

        mock_comment_repo.create.assert_called_once()
        assert result == comment

    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    @patch("app.services.comment_service.issue_repo")
    async def test_add_comment_to_closed_issue_rejected(
        self, mock_issue_repo, mock_comment_repo
    ):
        issue = _make_issue(status=IssueStatus.CLOSED)
        user = _make_user(user_id=1)

        mock_issue_repo.get_by_id = AsyncMock(return_value=issue)

        db = AsyncMock()
        data = CommentCreate(content="Hello")

        with pytest.raises(AppError) as exc_info:
            await comment_service.add_comment(db, user, issue_id=10, data=data)
        assert exc_info.value.status_code == 403
        assert "closed" in exc_info.value.message.lower()


# ── Delete Comment ───────────────────────────────────────────────────────


class TestDeleteComment:
    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    async def test_delete_comment_not_found(self, mock_comment_repo):
        user = _make_user(user_id=1)
        mock_comment_repo.get_by_id = AsyncMock(return_value=None)

        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await comment_service.delete_comment(db, user, comment_id=999)
        assert exc_info.value.status_code == 404

    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    async def test_delete_own_comment(self, mock_comment_repo):
        user = _make_user(user_id=1)
        comment = _make_comment(comment_id=50, user_id=1)

        mock_comment_repo.get_by_id = AsyncMock(return_value=comment)
        mock_comment_repo.delete = AsyncMock()

        db = AsyncMock()

        await comment_service.delete_comment(db, user, comment_id=50)

        mock_comment_repo.delete.assert_called_once_with(db, comment)

    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    async def test_delete_another_users_comment_rejected(self, mock_comment_repo):
        user = _make_user(user_id=99)
        comment = _make_comment(comment_id=50, user_id=1)

        mock_comment_repo.get_by_id = AsyncMock(return_value=comment)

        db = AsyncMock()

        with pytest.raises(AppError) as exc_info:
            await comment_service.delete_comment(db, user, comment_id=50)
        assert exc_info.value.status_code == 403
        assert "own" in exc_info.value.message.lower()


# ── List Comments ────────────────────────────────────────────────────────


class TestListComments:
    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    async def test_list_comments_returns_all(self, mock_comment_repo):
        comments = [
            _make_comment(comment_id=1, user_id=1),
            _make_comment(comment_id=2, user_id=2),
            _make_comment(comment_id=3, user_id=3),
        ]
        mock_comment_repo.list_by_issue = AsyncMock(return_value=comments)

        db = AsyncMock()

        result = await comment_service.list_comments(db, issue_id=10)

        assert result == comments
        assert len(result) == 3
        mock_comment_repo.list_by_issue.assert_called_once_with(db, 10)

    @pytest.mark.asyncio
    @patch("app.services.comment_service.comment_repo")
    async def test_list_comments_empty(self, mock_comment_repo):
        mock_comment_repo.list_by_issue = AsyncMock(return_value=[])

        db = AsyncMock()

        result = await comment_service.list_comments(db, issue_id=10)

        assert result == []
        assert len(result) == 0


# ── Schema Validation ────────────────────────────────────────────────────


class TestCommentValidation:
    def test_empty_content_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            CommentCreate(content="")

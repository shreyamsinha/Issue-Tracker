"""
Unit tests for Pydantic schema validation.

Tests field constraints defined in schemas — min/max lengths, patterns,
required vs optional fields, and enum defaults.
"""

import pydantic
import pytest

from app.models.issue import IssuePriority, IssueStatus
from app.schemas.auth import RegisterRequest
from app.schemas.issue import IssueCreate, IssueUpdate

# ── RegisterRequest ───────────────────────────────────────────────────────


class TestRegisterRequest:
    def test_valid_registration(self):
        r = RegisterRequest(
            email="alice@test.com", username="alice_99", password="securepass"
        )
        assert r.username == "alice_99"
        assert r.email == "alice@test.com"

    def test_short_username_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(email="a@test.com", username="ab", password="securepass")

    def test_long_username_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(
                email="a@test.com", username="a" * 33, password="securepass"
            )

    def test_invalid_username_chars_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(
                email="a@test.com", username="alice!", password="securepass"
            )

    def test_username_with_spaces_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(
                email="a@test.com", username="alice smith", password="securepass"
            )

    def test_short_password_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(email="a@test.com", username="alice", password="short")

    def test_long_password_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(email="a@test.com", username="alice", password="x" * 129)

    def test_invalid_email_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            RegisterRequest(
                email="not-an-email", username="alice", password="securepass"
            )

    def test_username_boundary_min(self):
        """Exactly 3 characters should be accepted."""
        r = RegisterRequest(email="a@test.com", username="abc", password="securepass")
        assert r.username == "abc"

    def test_username_boundary_max(self):
        """Exactly 32 characters should be accepted."""
        r = RegisterRequest(
            email="a@test.com", username="a" * 32, password="securepass"
        )
        assert len(r.username) == 32

    def test_password_boundary_min(self):
        """Exactly 8 characters should be accepted."""
        r = RegisterRequest(email="a@test.com", username="alice", password="12345678")
        assert len(r.password) == 8


# ── IssueCreate ───────────────────────────────────────────────────────────


class TestIssueCreate:
    def test_valid_issue(self):
        issue = IssueCreate(title="Fix the bug")
        assert issue.title == "Fix the bug"

    def test_default_priority_is_medium(self):
        issue = IssueCreate(title="Some issue")
        assert issue.priority == IssuePriority.MEDIUM

    def test_optional_fields_default_to_none(self):
        issue = IssueCreate(title="Minimal")
        assert issue.description is None
        assert issue.assignee_id is None
        assert issue.reviewer_id is None

    def test_empty_title_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            IssueCreate(title="")

    def test_title_too_long_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            IssueCreate(title="a" * 256)

    def test_title_boundary_max(self):
        """Exactly 255 characters should be accepted."""
        issue = IssueCreate(title="a" * 255)
        assert len(issue.title) == 255

    def test_custom_priority(self):
        issue = IssueCreate(title="High priority", priority=IssuePriority.HIGH)
        assert issue.priority == IssuePriority.HIGH

    def test_with_all_fields(self):
        issue = IssueCreate(
            title="Full issue",
            description="Detailed description",
            priority=IssuePriority.LOW,
            assignee_id=5,
            reviewer_id=10,
        )
        assert issue.assignee_id == 5
        assert issue.reviewer_id == 10


# ── IssueUpdate ───────────────────────────────────────────────────────────


class TestIssueUpdate:
    def test_all_fields_optional(self):
        """IssueUpdate with no arguments must succeed."""
        update = IssueUpdate()
        assert update.title is None
        assert update.description is None
        assert update.priority is None
        assert update.status is None
        assert update.assignee_id is None
        assert update.reviewer_id is None

    def test_empty_title_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            IssueUpdate(title="")

    def test_title_too_long_rejected(self):
        with pytest.raises(pydantic.ValidationError):
            IssueUpdate(title="a" * 256)

    def test_valid_status_update(self):
        update = IssueUpdate(status=IssueStatus.IN_PROGRESS)
        assert update.status == IssueStatus.IN_PROGRESS

    def test_valid_priority_update(self):
        update = IssueUpdate(priority=IssuePriority.CRITICAL)
        assert update.priority == IssuePriority.CRITICAL

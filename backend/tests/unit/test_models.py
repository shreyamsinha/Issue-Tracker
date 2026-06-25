"""
Tests for SQLAlchemy models — validates columns, constraints, and relationships.
"""

from datetime import datetime, timezone

import pytest
import sqlalchemy

from app.models.comment import Comment
from app.models.issue import Issue, IssuePriority, IssueStatus
from app.models.refresh_token import RefreshToken
from app.models.user import User

# ── Helpers ──────────────────────────────────────────────────────────────


def make_user(db_session, username="alice", email="alice@example.com"):
    """Shortcut to create and persist a user."""
    user = User(username=username, email=email, hashed_password="fakehash")
    db_session.add(user)
    db_session.commit()
    return user


def make_issue(db_session, owner, **overrides):
    """Shortcut to create and persist an issue."""
    defaults = dict(
        title="Bug report",
        description="Something broke",
        owner_id=owner.id,
    )
    defaults.update(overrides)
    issue = Issue(**defaults)
    db_session.add(issue)
    db_session.commit()
    return issue


# ── User Model ───────────────────────────────────────────────────────────


class TestUserModel:
    def test_create_user(self, db_session):
        make_user(db_session)
        saved = db_session.query(User).first()

        assert saved is not None
        assert saved.id is not None
        assert saved.username == "alice"
        assert saved.email == "alice@example.com"
        assert saved.hashed_password == "fakehash"

    def test_unique_email(self, db_session):
        make_user(db_session, username="alice", email="dup@example.com")
        db_session.add(
            User(username="bob", email="dup@example.com", hashed_password="h")
        )

        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_unique_username(self, db_session):
        make_user(db_session, username="alice", email="a1@example.com")
        db_session.add(
            User(username="alice", email="a2@example.com", hashed_password="h")
        )

        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_nullable_email_rejected(self, db_session):
        db_session.add(User(username="nomail", email=None, hashed_password="h"))
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_nullable_username_rejected(self, db_session):
        db_session.add(User(username=None, email="x@example.com", hashed_password="h"))
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()


# ── Issue Model ──────────────────────────────────────────────────────────


class TestIssueModel:
    def test_create_issue_defaults(self, db_session):
        owner = make_user(db_session)
        make_issue(db_session, owner)

        saved = db_session.query(Issue).first()
        assert saved.title == "Bug report"
        assert saved.status == IssueStatus.OPEN
        assert saved.priority == IssuePriority.MEDIUM
        assert saved.owner_id == owner.id
        assert saved.reviewer_id is None
        assert saved.assignee_id is None

    def test_issue_with_all_roles(self, db_session):
        owner = make_user(db_session, "owner", "owner@example.com")
        reviewer = make_user(db_session, "reviewer", "reviewer@example.com")
        assignee = make_user(db_session, "assignee", "assignee@example.com")

        make_issue(
            db_session,
            owner,
            reviewer_id=reviewer.id,
            assignee_id=assignee.id,
        )

        saved = db_session.query(Issue).first()
        assert saved.owner_id == owner.id
        assert saved.reviewer_id == reviewer.id
        assert saved.assignee_id == assignee.id

    def test_issue_requires_owner(self, db_session):
        """owner_id is nullable=False, so this must fail."""
        db_session.add(Issue(title="No owner", owner_id=None))
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_issue_fk_must_reference_real_user(self, db_session):
        """FK to a nonexistent user should fail (thanks to PRAGMA foreign_keys=ON)."""
        db_session.add(Issue(title="Ghost owner", owner_id=99999))
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_issue_status_values(self, db_session):
        """Ensure every IssueStatus value can be stored and read back."""
        owner = make_user(db_session)
        for status in IssueStatus:
            issue = Issue(
                title=f"Issue {status.value}",
                owner_id=owner.id,
                status=status,
            )
            db_session.add(issue)
        db_session.commit()

        issues = db_session.query(Issue).all()
        stored_statuses = {i.status for i in issues}
        assert stored_statuses == set(IssueStatus)


# ── Comment Model ────────────────────────────────────────────────────────


class TestCommentModel:
    def test_create_comment(self, db_session):
        user = make_user(db_session)
        issue = make_issue(db_session, user)

        comment = Comment(content="Looks good", issue_id=issue.id, user_id=user.id)
        db_session.add(comment)
        db_session.commit()

        saved = db_session.query(Comment).first()
        assert saved.content == "Looks good"
        assert saved.user_id == user.id
        assert saved.issue_id == issue.id

    def test_comment_requires_content(self, db_session):
        user = make_user(db_session)
        issue = make_issue(db_session, user)

        db_session.add(Comment(content=None, issue_id=issue.id, user_id=user.id))
        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_comments_cascade_on_issue_delete(self, db_session):
        """Deleting an issue should delete its comments.

        cascade='all, delete-orphan' on Issue.comments.
        """
        user = make_user(db_session)
        issue = make_issue(db_session, user)
        db_session.add(Comment(content="bye", issue_id=issue.id, user_id=user.id))
        db_session.commit()

        assert db_session.query(Comment).count() == 1
        db_session.delete(issue)
        db_session.commit()
        assert db_session.query(Comment).count() == 0


# ── RefreshToken Model ───────────────────────────────────────────────────


class TestRefreshTokenModel:
    def test_create_token(self, db_session):
        user = make_user(db_session)
        token = RefreshToken(
            jti="unique-token-id",
            user_id=user.id,
            expires_at=datetime(2026, 12, 31, tzinfo=timezone.utc),
        )
        db_session.add(token)
        db_session.commit()

        saved = db_session.query(RefreshToken).first()
        assert saved.jti == "unique-token-id"
        assert saved.is_revoked is False  # default
        assert saved.device_info is None  # nullable

    def test_jti_must_be_unique(self, db_session):
        user = make_user(db_session)
        exp = datetime(2026, 12, 31, tzinfo=timezone.utc)

        db_session.add(RefreshToken(jti="same", user_id=user.id, expires_at=exp))
        db_session.commit()
        db_session.add(RefreshToken(jti="same", user_id=user.id, expires_at=exp))

        with pytest.raises(sqlalchemy.exc.IntegrityError):
            db_session.commit()
        db_session.rollback()


# ── CRUD Operations ──────────────────────────────────────────────────────


class TestCRUDOperations:
    def test_update_user_email(self, db_session):
        user = make_user(db_session)
        user.email = "new@example.com"
        db_session.commit()

        assert db_session.query(User).first().email == "new@example.com"

    def test_delete_user(self, db_session):
        user = make_user(db_session)
        db_session.delete(user)
        db_session.commit()
        assert db_session.query(User).count() == 0

    def test_user_issues_relationship(self, db_session):
        """Verify the User.owned_issues relationship loads correctly."""
        user = make_user(db_session)
        make_issue(db_session, user, title="Issue 1")
        make_issue(db_session, user, title="Issue 2")

        db_session.refresh(user)
        assert len(user.owned_issues) == 2

    def test_issue_comments_relationship(self, db_session):
        user = make_user(db_session)
        issue = make_issue(db_session, user)
        db_session.add(Comment(content="c1", issue_id=issue.id, user_id=user.id))
        db_session.add(Comment(content="c2", issue_id=issue.id, user_id=user.id))
        db_session.commit()

        db_session.refresh(issue)
        assert len(issue.comments) == 2

"""
User model.

No system-level roles. Access control is entirely issue-level:
- owner/reviewer/assignee on a given issue determines permissions.
- Any authenticated user can create an issue (becomes owner).
- Any authenticated user can view any issue.
- Any authenticated user can comment on any issue.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database_base import Base
from app.models.base import TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    # Issue-level relationships
    owned_issues = relationship(
        "Issue",
        back_populates="owner",
        foreign_keys="Issue.owner_id",
    )
    reviewing_issues = relationship(
        "Issue",
        back_populates="reviewer",
        foreign_keys="Issue.reviewer_id",
    )
    assigned_issues = relationship(
        "Issue",
        back_populates="assignee",
        foreign_keys="Issue.assignee_id",
    )
    comments = relationship("Comment", back_populates="user")
    refresh_tokens = relationship(
        "RefreshToken",
        back_populates="user",
    )

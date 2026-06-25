from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.comment import Comment


async def create(
    db: AsyncSession,
    *,
    content: str,
    issue_id: int,
    user_id: int,
) -> Comment:
    comment = Comment(
        content=content,
        issue_id=issue_id,
        user_id=user_id,
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment, attribute_names=["user"])
    return comment


async def list_by_issue(
    db: AsyncSession,
    issue_id: int,
) -> list[Comment]:
    result = await db.execute(
        select(Comment)
        .where(Comment.issue_id == issue_id)
        .options(selectinload(Comment.user))
        .order_by(Comment.created_at.asc())
    )
    return list(result.scalars().all())


async def get_by_id(
    db: AsyncSession,
    comment_id: int,
) -> Comment | None:
    result = await db.execute(
        select(Comment)
        .where(Comment.id == comment_id)
        .options(selectinload(Comment.user))
    )
    return result.scalar_one_or_none()


async def delete(db: AsyncSession, comment: Comment) -> None:
    await db.delete(comment)
    await db.commit()

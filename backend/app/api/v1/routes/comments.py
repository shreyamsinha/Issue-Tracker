from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse
from app.services import comment_service

router = APIRouter()


@router.get("/issues/{issue_id}/comments", response_model=list[CommentResponse])
async def list_comments(
    issue_id: int,
    db: AsyncSession = Depends(get_db),
) -> list[CommentResponse]:
    return await comment_service.list_comments(db, issue_id)  # type: ignore[return-value]


@router.post(
    "/issues/{issue_id}/comments",
    response_model=CommentResponse,
    status_code=201,
)
async def create_comment(
    issue_id: int,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CommentResponse:
    return await comment_service.add_comment(db, current_user, issue_id, data)  # type: ignore[return-value]


@router.delete("/comments/{comment_id}", status_code=204)
async def delete_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    await comment_service.delete_comment(db, current_user, comment_id)

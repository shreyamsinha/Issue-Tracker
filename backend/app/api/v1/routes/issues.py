from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.dependencies import get_current_user
from app.models.issue import IssuePriority, IssueStatus
from app.models.user import User
from app.schemas.issue import (
    IssueCreate,
    IssueFilterParams,
    IssueListResponse,
    IssueResponse,
    IssueUpdate,
)
from app.services import issue_service

router = APIRouter(prefix="/issues", tags=["issues"])


@router.get("", response_model=IssueListResponse)
async def list_issues(
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
    status_filter: IssueStatus | None = Query(None, alias="status"),
    priority: IssuePriority | None = None,
    assignee_id: int | None = None,
    reviewer_id: int | None = None,
    q: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> IssueListResponse:
    filters = IssueFilterParams(
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        reviewer_id=reviewer_id,
        q=q,
        limit=limit,
        offset=offset,
    )
    issues, total = await issue_service.list_issues(db, filters=filters)
    return IssueListResponse(
        items=[IssueResponse.model_validate(i) for i in issues],
        total=total,
        limit=filters.limit,
        offset=filters.offset,
    )


@router.post(
    "",
    response_model=IssueResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_issue(
    data: IssueCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> IssueResponse:
    issue = await issue_service.create_issue(
        db,
        data,
        current_user.id,  # type: ignore[arg-type]
    )
    return IssueResponse.model_validate(issue)


@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> IssueResponse:
    issue = await issue_service.get_issue(db, issue_id)
    return IssueResponse.model_validate(issue)


@router.patch("/{issue_id}", response_model=IssueResponse)
async def update_issue(
    issue_id: int,
    data: IssueUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> IssueResponse:
    issue = await issue_service.update_issue(
        db,
        issue_id,
        data,
        current_user.id,  # type: ignore[arg-type]
    )
    return IssueResponse.model_validate(issue)


@router.delete("/{issue_id}")
async def delete_issue(
    issue_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    await issue_service.delete_issue(
        db,
        issue_id,
        current_user.id,  # type: ignore[arg-type]
    )
    return {"detail": "Issue deleted."}

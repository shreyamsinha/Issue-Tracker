from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserSummary


class CommentCreate(BaseModel):
    content: str = Field(min_length=1)


class CommentResponse(BaseModel):
    id: int
    issue_id: int
    user: UserSummary
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

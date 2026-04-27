from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.comment import CommentResponse
from app.schemas.user import UserSummary


class TaskCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=2000)
    project_id: int
    assignee_id: int | None = None
    priority: str = Field(pattern="^(low|medium|high)$")


class TaskUpdateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=2000)
    status: str = Field(pattern="^(todo|in_progress|done)$")
    priority: str = Field(pattern="^(low|medium|high)$")
    assignee_id: int | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: str
    priority: str
    project_id: int
    created_at: datetime
    updated_at: datetime
    creator: UserSummary
    assignee: UserSummary | None = None
    comments: list[CommentResponse]


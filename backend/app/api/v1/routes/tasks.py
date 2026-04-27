from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.comment import CommentCreateRequest, CommentResponse
from app.schemas.task import TaskCreateRequest, TaskResponse, TaskUpdateRequest
from app.services.task_service import TaskService


router = APIRouter()
comments_router = APIRouter()


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    db: DbSession,
    _: CurrentUser,
    project_id: int | None = Query(default=None),
    status: str | None = Query(default=None, pattern="^(todo|in_progress|done)$"),
) -> list[TaskResponse]:
    return TaskService(db).list_tasks(project_id=project_id, status=status)


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    payload: TaskCreateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> TaskResponse:
    return TaskService(db).create_task(current_user, payload)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> TaskResponse:
    return TaskService(db).update_task(current_user, task_id, payload)


@router.delete("/{task_id}")
def delete_task(task_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, str]:
    return TaskService(db).delete_task(current_user, task_id)


@router.post("/{task_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment(
    task_id: int,
    payload: CommentCreateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> CommentResponse:
    return TaskService(db).add_comment(current_user, task_id, payload)


@comments_router.delete("/{comment_id}")
def delete_comment(comment_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, str]:
    return TaskService(db).delete_comment(current_user, comment_id)

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.comment import Comment
from app.models.project import Project
from app.models.task import Task


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_tasks(self, project_id: int | None = None, status: str | None = None) -> list[Task]:
        stmt = (
            select(Task)
            .options(
                selectinload(Task.creator),
                selectinload(Task.assignee),
                selectinload(Task.comments).selectinload(Comment.author),
            )
            .order_by(Task.created_at.desc())
        )
        if project_id is not None:
            stmt = stmt.where(Task.project_id == project_id)
        if status is not None:
            stmt = stmt.where(Task.status == status)
        return list(self.db.scalars(stmt))

    def get_by_id(self, task_id: int) -> Task | None:
        stmt = (
            select(Task)
            .where(Task.id == task_id)
            .options(
                selectinload(Task.project).selectinload(Project.owner),
                selectinload(Task.creator),
                selectinload(Task.assignee),
                selectinload(Task.comments).selectinload(Comment.author),
            )
        )
        return self.db.scalar(stmt)

    def create(self, task: Task) -> Task:
        self.db.add(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)

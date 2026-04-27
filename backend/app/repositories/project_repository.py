from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project
from app.models.task import Task


class ProjectRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_projects(self) -> list[Project]:
        stmt = (
            select(Project)
            .options(selectinload(Project.owner), selectinload(Project.tasks).selectinload(Task.assignee))
            .order_by(Project.created_at.desc())
        )
        return list(self.db.scalars(stmt))

    def get_by_id(self, project_id: int) -> Project | None:
        stmt = (
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.owner), selectinload(Project.tasks))
        )
        return self.db.scalar(stmt)

    def create(self, project: Project) -> Project:
        self.db.add(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)


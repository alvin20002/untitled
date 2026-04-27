from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.cache import dashboard_cache
from app.core.errors import AppError
from app.models.project import Project
from app.models.user import User
from app.repositories.project_repository import ProjectRepository
from app.schemas.project import ProjectCreateRequest, ProjectResponse, ProjectUpdateRequest
from app.services.audit_service import record_event
from app.services.presenters import project_response


class ProjectService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.projects = ProjectRepository(db)

    def list_projects(self) -> list[ProjectResponse]:
        return [project_response(project) for project in self.projects.list_projects()]

    def create_project(self, current_user: User, payload: ProjectCreateRequest) -> ProjectResponse:
        project = Project(
            name=payload.name.strip(),
            description=payload.description.strip(),
            owner_id=current_user.id,
        )
        self.projects.create(project)
        self.db.flush()
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="project.created",
            entity_type="project",
            entity_id=project.id,
            details={"name": project.name},
        )
        self.db.commit()
        self.db.refresh(project)
        project = self._get_project_or_404(project.id)
        self._invalidate_cache()
        return project_response(project)

    def update_project(
        self,
        current_user: User,
        project_id: int,
        payload: ProjectUpdateRequest,
    ) -> ProjectResponse:
        project = self._get_project_or_404(project_id)
        self._ensure_can_manage_project(current_user, project)
        project.name = payload.name.strip()
        project.description = payload.description.strip()
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="project.updated",
            entity_type="project",
            entity_id=project.id,
            details={"name": project.name},
        )
        self.db.commit()
        self.db.refresh(project)
        project = self._get_project_or_404(project.id)
        self._invalidate_cache()
        return project_response(project)

    def delete_project(self, current_user: User, project_id: int) -> dict[str, str]:
        project = self._get_project_or_404(project_id)
        self._ensure_can_manage_project(current_user, project)
        record_event(
            self.db,
            actor_id=current_user.id,
            event_type="project.deleted",
            entity_type="project",
            entity_id=project.id,
            details={"name": project.name},
        )
        self.projects.delete(project)
        self.db.commit()
        self._invalidate_cache()
        return {"status": "deleted"}

    def _get_project_or_404(self, project_id: int) -> Project:
        project = self.projects.get_by_id(project_id)
        if project is None:
            raise AppError("Project was not found.", 404, "project_not_found")
        return project

    @staticmethod
    def _ensure_can_manage_project(current_user: User, project: Project) -> None:
        if current_user.role == "admin" or project.owner_id == current_user.id:
            return
        raise AppError("You do not have permission to modify this project.", 403, "forbidden")

    @staticmethod
    def _invalidate_cache() -> None:
        dashboard_cache.invalidate_prefix("dashboard:")

from __future__ import annotations

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.project import ProjectCreateRequest, ProjectResponse, ProjectUpdateRequest
from app.services.project_service import ProjectService


router = APIRouter()


@router.get("", response_model=list[ProjectResponse])
def list_projects(db: DbSession, _: CurrentUser) -> list[ProjectResponse]:
    return ProjectService(db).list_projects()


@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(
    payload: ProjectCreateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> ProjectResponse:
    return ProjectService(db).create_project(current_user, payload)


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    payload: ProjectUpdateRequest,
    db: DbSession,
    current_user: CurrentUser,
) -> ProjectResponse:
    return ProjectService(db).update_project(current_user, project_id, payload)


@router.delete("/{project_id}")
def delete_project(project_id: int, db: DbSession, current_user: CurrentUser) -> dict[str, str]:
    return ProjectService(db).delete_project(current_user, project_id)

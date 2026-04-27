from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import DbSession, require_admin
from app.models.user import User
from app.schemas.audit import AuditEventResponse
from app.schemas.user import RoleUpdateRequest, UserSummary
from app.services.admin_service import AdminService


router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/users", response_model=list[UserSummary])
def list_users(db: DbSession, _: User = Depends(require_admin)) -> list[UserSummary]:
    return AdminService(db).list_users()


@router.patch("/users/{user_id}/role", response_model=UserSummary)
def update_role(
    user_id: int,
    payload: RoleUpdateRequest,
    db: DbSession,
    current_user: User = Depends(require_admin),
) -> UserSummary:
    return AdminService(db).update_role(current_user, user_id, payload)


@router.get("/audit-events", response_model=list[AuditEventResponse])
def list_audit_events(db: DbSession, _: User = Depends(require_admin)) -> list[AuditEventResponse]:
    return AdminService(db).list_audit_events()


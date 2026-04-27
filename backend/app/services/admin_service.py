from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.user import User
from app.repositories.audit_repository import AuditRepository
from app.repositories.user_repository import UserRepository
from app.schemas.audit import AuditEventResponse
from app.schemas.user import RoleUpdateRequest, UserSummary
from app.services.audit_service import record_event
from app.services.presenters import audit_event_response, user_summary


class AdminService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.audit = AuditRepository(db)

    def list_users(self) -> list[UserSummary]:
        return [user_summary(user) for user in self.users.list_users()]

    def update_role(self, actor: User, user_id: int, payload: RoleUpdateRequest) -> UserSummary:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise AppError("User was not found.", 404, "user_not_found")
        user.role = payload.role
        record_event(
            self.db,
            actor_id=actor.id,
            event_type="user.role_changed",
            entity_type="user",
            entity_id=user.id,
            details={"new_role": user.role},
        )
        self.db.commit()
        self.db.refresh(user)
        return user_summary(user)

    def list_audit_events(self) -> list[AuditEventResponse]:
        return [audit_event_response(event) for event in self.audit.list_events(limit=50)]


from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthResponse, LoginRequest, MeResponse, RegisterRequest
from app.services.audit_service import record_event
from app.services.presenters import user_summary


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def register(self, payload: RegisterRequest) -> AuthResponse:
        if self.users.get_by_email(payload.email):
            raise AppError("An account with this email already exists.", 409, "email_in_use")

        user = User(
            full_name=payload.full_name.strip(),
            email=payload.email,
            password_hash=hash_password(payload.password),
            role="member",
        )
        self.users.create(user)
        self.db.flush()
        record_event(
            self.db,
            actor_id=None,
            event_type="user.registered",
            entity_type="user",
            entity_id=user.id,
            details={"email": user.email},
        )
        self.db.commit()
        self.db.refresh(user)
        token = create_access_token(user.id, user.email, user.role)
        return AuthResponse(access_token=token, user=user_summary(user))

    def login(self, payload: LoginRequest) -> AuthResponse:
        user = self.users.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise AppError("Email or password is incorrect.", 401, "invalid_credentials")

        record_event(
            self.db,
            actor_id=user.id,
            event_type="user.logged_in",
            entity_type="user",
            entity_id=user.id,
            details={"email": user.email},
        )
        self.db.commit()
        token = create_access_token(user.id, user.email, user.role)
        return AuthResponse(access_token=token, user=user_summary(user))

    @staticmethod
    def me(user: User) -> MeResponse:
        return MeResponse.model_validate(user)

from __future__ import annotations

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.schemas.user import UserSummary
from app.services.presenters import user_summary


class UserService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)

    def list_users(self) -> list[UserSummary]:
        return [user_summary(user) for user in self.users.list_users()]


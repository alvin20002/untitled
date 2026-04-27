from __future__ import annotations

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.user import UserSummary
from app.services.user_service import UserService


router = APIRouter()


@router.get("", response_model=list[UserSummary])
def list_users(db: DbSession, _: CurrentUser) -> list[UserSummary]:
    return UserService(db).list_users()


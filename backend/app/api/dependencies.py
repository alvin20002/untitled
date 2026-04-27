from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository


bearer_scheme = HTTPBearer(auto_error=False)


DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    if credentials is None:
        raise AppError("Authentication credentials were not provided.", 401, "authentication_required")

    claims = decode_access_token(credentials.credentials)
    user_id = int(claims.get("sub", "0"))
    user = UserRepository(db).get_by_id(user_id)
    if user is None:
        raise AppError("The authenticated user no longer exists.", 401, "invalid_token")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(current_user: CurrentUser) -> User:
    if current_user.role != "admin":
        raise AppError("You do not have permission to perform this action.", 403, "forbidden")
    return current_user


from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.comment import Comment


class CommentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, comment_id: int) -> Comment | None:
        stmt = select(Comment).where(Comment.id == comment_id).options(selectinload(Comment.author))
        return self.db.scalar(stmt)

    def create(self, comment: Comment) -> Comment:
        self.db.add(comment)
        return comment

    def delete(self, comment: Comment) -> None:
        self.db.delete(comment)


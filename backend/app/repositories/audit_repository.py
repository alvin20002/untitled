from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.audit_event import AuditEvent


class AuditRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, event: AuditEvent) -> AuditEvent:
        self.db.add(event)
        return event

    def list_events(self, limit: int = 50) -> list[AuditEvent]:
        stmt = (
            select(AuditEvent)
            .options(selectinload(AuditEvent.actor))
            .order_by(AuditEvent.created_at.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

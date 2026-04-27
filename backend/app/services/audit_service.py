from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent
from app.repositories.audit_repository import AuditRepository


def record_event(
    db: Session,
    *,
    actor_id: int | None,
    event_type: str,
    entity_type: str,
    entity_id: int | None,
    details: dict,
) -> AuditEvent:
    event = AuditEvent(
        actor_id=actor_id,
        event_type=event_type,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
    return AuditRepository(db).create(event)


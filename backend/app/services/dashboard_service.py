from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.cache import dashboard_cache
from app.core.config import get_settings
from app.models.project import Project
from app.models.task import Task
from app.repositories.audit_repository import AuditRepository
from app.schemas.dashboard import DashboardSummaryResponse


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def get_summary(self, *, cache_scope: str = "all") -> DashboardSummaryResponse:
        cache_key = f"dashboard:{cache_scope}"
        cached = dashboard_cache.get(cache_key)
        if cached is not None:
            return DashboardSummaryResponse.model_validate(cached)

        project_total = self.db.scalar(select(func.count(Project.id))) or 0
        task_total = self.db.scalar(select(func.count(Task.id))) or 0
        status_rows = self.db.execute(select(Task.status, func.count(Task.id)).group_by(Task.status)).all()
        tasks_by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for status, count in status_rows:
            tasks_by_status[status] = count

        tasks_due_attention = task_total - tasks_by_status.get("done", 0)
        recent_events = AuditRepository(self.db).list_events(limit=8)
        payload = DashboardSummaryResponse(
            project_total=project_total,
            task_total=task_total,
            tasks_by_status=tasks_by_status,
            tasks_due_attention=tasks_due_attention,
            recent_activity=[
                {
                    "id": event.id,
                    "event_type": event.event_type,
                    "entity_type": event.entity_type,
                    "entity_id": event.entity_id,
                    "actor_name": event.actor.full_name if event.actor else "System",
                    "created_at": event.created_at.isoformat(),
                    "details": event.details,
                }
                for event in recent_events
            ],
            cache_ttl_seconds=self.settings.cache_ttl_seconds,
        )
        dashboard_cache.set(cache_key, payload.model_dump(), ttl_seconds=self.settings.cache_ttl_seconds)
        return payload


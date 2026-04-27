from __future__ import annotations

from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    project_total: int
    task_total: int
    tasks_by_status: dict[str, int]
    tasks_due_attention: int
    recent_activity: list[dict]
    cache_ttl_seconds: int


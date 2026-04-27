from __future__ import annotations

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard_service import DashboardService


router = APIRouter()


@router.get("/summary", response_model=DashboardSummaryResponse)
def summary(db: DbSession, current_user: CurrentUser) -> DashboardSummaryResponse:
    return DashboardService(db).get_summary(cache_scope=current_user.role)

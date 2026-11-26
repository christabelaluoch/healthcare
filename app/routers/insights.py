"""Insights endpoints (Mood Insights screen)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.insight import InsightSummaryOut
from app.services import insights_service
from app.utils.enums import InsightsPeriod

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/summary", response_model=InsightSummaryOut)
def get_summary(
    period: InsightsPeriod = Query(default=InsightsPeriod.WEEK),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InsightSummaryOut:
    """Mood analytics for the selected tab: week | month | all."""
    return insights_service.get_summary(db, user_id=current_user.id, period=period.value)

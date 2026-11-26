"""Personalized plan endpoints (Your Personalized Plan screen)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.plan import PlanOut, TaskToggleIn
from app.services import plan_service

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("/today", response_model=PlanOut)
def get_today_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlanOut:
    """Today's plan — generated on first request from the user's latest mood."""
    return plan_service.get_or_generate_today_plan(db, user=current_user)


@router.post("/generate", response_model=PlanOut)
def generate_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlanOut:
    """(Re)generate today's plan from the user's latest mood."""
    return plan_service.get_or_generate_today_plan(db, user=current_user, regenerate=True)


@router.patch("/tasks/{task_id}", response_model=PlanOut)
def toggle_task(
    task_id: int,
    data: TaskToggleIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PlanOut:
    """Check off (or uncheck) a task; progress is recomputed."""
    return plan_service.toggle_task(db, user=current_user, task_id=task_id, data=data)

"""Plan repository — the only place that queries wellness_plans/plan_tasks."""

from datetime import date, datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.plan import PlanTask, WellnessPlan


def get_plan_for_date(db: Session, *, user_id: int, plan_date: date) -> WellnessPlan | None:
    return (
        db.query(WellnessPlan)
        .filter(WellnessPlan.user_id == user_id, WellnessPlan.plan_date == plan_date)
        .first()
    )


def create_plan(
    db: Session,
    *,
    user_id: int,
    plan_date: date,
    source_mood: str | None,
    task_templates: list[dict],
) -> WellnessPlan:
    plan = WellnessPlan(user_id=user_id, plan_date=plan_date, source_mood=source_mood)
    db.add(plan)
    db.flush()  # get plan.id before adding tasks

    for position, template in enumerate(task_templates):
        db.add(
            PlanTask(
                plan_id=plan.id,
                title=template["title"],
                description=template.get("description", ""),
                task_type=template.get("task_type", "general"),
                position=position,
            )
        )
    db.commit()
    db.refresh(plan)
    return plan


def delete_plan(db: Session, plan: WellnessPlan) -> None:
    db.delete(plan)
    db.commit()


def get_task_for_user(db: Session, *, task_id: int, user_id: int) -> PlanTask:
    task = (
        db.query(PlanTask)
        .join(WellnessPlan, PlanTask.plan_id == WellnessPlan.id)
        .filter(PlanTask.id == task_id, WellnessPlan.user_id == user_id)
        .first()
    )
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan task not found")
    return task


def set_task_completed(db: Session, task: PlanTask, is_completed: bool) -> PlanTask:
    task.is_completed = is_completed
    task.completed_at = datetime.now(timezone.utc) if is_completed else None
    db.commit()
    db.refresh(task)
    return task


def recompute_progress(db: Session, plan: WellnessPlan) -> WellnessPlan:
    total = len(plan.tasks)
    done = sum(1 for t in plan.tasks if t.is_completed)
    plan.progress_pct = round(done / total * 100) if total else 0
    plan.status = "completed" if plan.progress_pct == 100 else "active"
    db.commit()
    db.refresh(plan)
    return plan

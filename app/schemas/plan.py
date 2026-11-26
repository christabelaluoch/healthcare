"""Personalized plan Pydantic schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class PlanTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    task_type: str
    position: int
    is_completed: bool
    completed_at: datetime | None


class PlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plan_date: date
    source_mood: str | None
    progress_pct: int
    status: str
    tasks: list[PlanTaskOut]


class TaskToggleIn(BaseModel):
    """PATCH /plans/tasks/{task_id} body."""

    is_completed: bool

"""Personalized plan business logic — mood-driven daily task plans.

Generation rules (from the architecture doc): the user's latest mood decides
which task bank is used; heavy moods get calming tasks first (breathing
before everything, exactly like the mockup screen).
"""

from datetime import date

from sqlalchemy.orm import Session

from app.models.plan import PlanTask, WellnessPlan
from app.models.user import User
from app.repositories import mood_repository, plan_repository
from app.schemas.plan import PlanOut, TaskToggleIn
from app.utils.enums import MOOD_VALENCE, Mood

TASK_BANK: dict[str, list[dict]] = {
    # Heavy moods (sad, overwhelmed, anxious, stressed, meh)
    "heavy": [
        {
            "title": "Try a 5-minute breathing exercise",
            "description": "Open Breathing Exercises and follow Deep Calm Breathing.",
            "task_type": "breathing",
        },
        {
            "title": "Write down 3 things you're grateful for",
            "description": "Use the gratitude journal — small positives add up.",
            "task_type": "journal",
        },
        {
            "title": "Take a short break and do something you enjoy",
            "description": "Music, a walk, a snack — you deserve it.",
            "task_type": "break",
        },
        {
            "title": "Read Managing Anxiety",
            "description": "A 4-minute read with simple grounding techniques.",
            "task_type": "resource",
        },
        {
            "title": "Reach out to someone you trust",
            "description": "A short chat can lighten a heavy day.",
            "task_type": "social",
        },
    ],
    # Neutral (okay) and unknown
    "neutral": [
        {
            "title": "Try a 5-minute breathing exercise",
            "description": "Box Breathing keeps a steady, calm rhythm.",
            "task_type": "breathing",
        },
        {
            "title": "Write down 3 things you're grateful for",
            "description": "Gratitude shifts attention to what is going right.",
            "task_type": "journal",
        },
        {
            "title": "Take a 10-minute walk",
            "description": "Movement is a natural mood booster.",
            "task_type": "movement",
        },
    ],
    # Positive (great, happy, calm) — celebrate and protect the streak
    "positive": [
        {
            "title": "Write down what made today good",
            "description": "Capture the moment so future-you can revisit it.",
            "task_type": "journal",
        },
        {
            "title": "Do something kind for someone else",
            "description": "Kindness multiplies good moods.",
            "task_type": "social",
        },
        {
            "title": "Keep the momentum — take a 10-minute walk",
            "description": "Fresh air keeps the good feeling going.",
            "task_type": "movement",
        },
    ],
}

TASKS_PER_PLAN = 3


def _category_for_mood(source_mood: str | None) -> str:
    if source_mood is None:
        return "neutral"
    valence = MOOD_VALENCE[Mood(source_mood)]
    if valence >= 4:
        return "positive"
    if valence == 3:
        return "neutral"
    return "heavy"


def _latest_mood_of_today(db: Session, user_id: int) -> str | None:
    entries = mood_repository.entries_for_day(db, user_id=user_id, day=date.today())
    return entries[0].mood if entries else None


def get_or_generate_today_plan(db: Session, *, user: User, regenerate: bool = False) -> PlanOut:
    plan = plan_repository.get_plan_for_date(db, user_id=user.id, plan_date=date.today())

    if plan is None or regenerate:
        source_mood = _latest_mood_of_today(db, user.id)
        category = _category_for_mood(source_mood)
        templates = TASK_BANK[category][:TASKS_PER_PLAN]
        if plan is not None:
            plan_repository.delete_plan(db, plan)  # regenerate replaces today's plan
        plan = plan_repository.create_plan(
            db,
            user_id=user.id,
            plan_date=date.today(),
            source_mood=source_mood,
            task_templates=templates,
        )

    return PlanOut.model_validate(plan)


def toggle_task(db: Session, *, user: User, task_id: int, data: TaskToggleIn) -> PlanOut:
    task: PlanTask = plan_repository.get_task_for_user(db, task_id=task_id, user_id=user.id)
    plan_repository.set_task_completed(db, task, data.is_completed)
    plan = plan_repository.get_plan_for_date(
        db, user_id=user.id, plan_date=date.today()
    )
    if plan is not None:
        plan = plan_repository.recompute_progress(db, plan)
    return PlanOut.model_validate(plan)

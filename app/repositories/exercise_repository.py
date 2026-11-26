"""Exercise repository — the only place that queries breathing tables."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.exercise import BreathingExercise, BreathingSession


def list_exercises(db: Session) -> list[BreathingExercise]:
    return db.query(BreathingExercise).order_by(BreathingExercise.id.asc()).all()


def get_exercise(db: Session, exercise_id: int) -> BreathingExercise:
    exercise = db.get(BreathingExercise, exercise_id)
    if exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Breathing exercise not found",
        )
    return exercise


def get_by_name(db: Session, name: str) -> BreathingExercise | None:
    return db.query(BreathingExercise).filter(BreathingExercise.name == name).first()


def create_session(
    db: Session, *, user_id: int, exercise_id: int, duration_seconds: int
) -> BreathingSession:
    session = BreathingSession(
        user_id=user_id,
        exercise_id=exercise_id,
        duration_seconds=duration_seconds,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

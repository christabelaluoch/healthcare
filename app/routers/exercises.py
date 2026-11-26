"""Breathing exercise endpoints (Breathing Exercise screen)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.exercise import ExerciseOut, SessionCreate, SessionOut
from app.services import exercise_service

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.get("", response_model=list[ExerciseOut])
def list_exercises(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ExerciseOut]:
    """Curated breathing exercise library (seeded content)."""
    return exercise_service.list_exercises(db)


@router.get("/{exercise_id}", response_model=ExerciseOut)
def get_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExerciseOut:
    """One exercise with its timed pattern (inhale/hold/exhale steps)."""
    return exercise_service.get_exercise(db, exercise_id)


@router.post(
    "/{exercise_id}/complete", response_model=SessionOut, status_code=status.HTTP_201_CREATED
)
def complete_session(
    exercise_id: int,
    data: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SessionOut:
    """Log a completed breathing session (called when the user finishes the animation)."""
    return exercise_service.complete_session(db, user=current_user, exercise_id=exercise_id, data=data)

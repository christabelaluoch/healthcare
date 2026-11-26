"""Breathing exercise business logic."""

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories import exercise_repository
from app.schemas.exercise import ExerciseOut, SessionCreate, SessionOut


def list_exercises(db: Session) -> list[ExerciseOut]:
    return [ExerciseOut.model_validate(e) for e in exercise_repository.list_exercises(db)]


def get_exercise(db: Session, exercise_id: int) -> ExerciseOut:
    return ExerciseOut.model_validate(exercise_repository.get_exercise(db, exercise_id))


def complete_session(db: Session, *, user: User, exercise_id: int, data: SessionCreate) -> SessionOut:
    # Ensures the exercise exists (raises 404 otherwise)
    exercise_repository.get_exercise(db, exercise_id)
    session = exercise_repository.create_session(
        db,
        user_id=user.id,
        exercise_id=exercise_id,
        duration_seconds=data.duration_seconds,
    )
    return SessionOut.model_validate(session)

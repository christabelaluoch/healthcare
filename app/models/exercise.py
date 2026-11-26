"""Breathing exercise ORM models — Breathing Exercise screen.

`breathing_exercises`  : curated library (seeded), each with a timed pattern
`breathing_sessions`   : user completions, used for engagement tracking
"""

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BreathingExercise(Base):
    __tablename__ = "breathing_exercises"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    icon: Mapped[str] = mapped_column(String(50), default="lotus", nullable=False)
    # Timed pattern, e.g. [{"phase": "inhale", "seconds": 4}, {"phase": "hold", "seconds": 4}, ...]
    pattern: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<BreathingExercise id={self.id} name={self.name!r}>"


class BreathingSession(Base):
    __tablename__ = "breathing_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("breathing_exercises.id", ondelete="CASCADE"), index=True, nullable=False
    )
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<BreathingSession id={self.id} user_id={self.user_id} exercise_id={self.exercise_id}>"

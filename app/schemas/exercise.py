"""Breathing exercise Pydantic schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BreathPhase(BaseModel):
    """One timed step of a breathing pattern, e.g. inhale for 4 seconds."""

    phase: Literal["inhale", "hold", "exhale", "hold_empty"]
    seconds: int = Field(gt=0, le=20)


class ExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    icon: str
    pattern: list[BreathPhase]


class SessionCreate(BaseModel):
    """POST /exercises/{id}/complete body."""

    duration_seconds: int = Field(gt=0, le=3600)


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    exercise_id: int
    duration_seconds: int
    completed_at: datetime

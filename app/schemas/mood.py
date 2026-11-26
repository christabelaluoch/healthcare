"""Mood Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.utils.enums import Mood


class MoodCreate(BaseModel):
    """POST /moods body — the Mood Check-In screen."""

    mood: Mood
    note: str | None = Field(default=None, max_length=500)  # "e.g. work stress, family..."


class MoodOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    mood: Mood
    valence_score: int
    note: str | None
    created_at: datetime


class MoodListOut(BaseModel):
    """Paginated mood history."""

    items: list[MoodOut]
    total: int
    limit: int
    offset: int

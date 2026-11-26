"""Daily challenge and journal Pydantic schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ChallengeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    icon: str


class ChallengeTodayOut(ChallengeOut):
    """Today's challenge plus whether the user already completed it."""

    completed_today: bool = False  # default lets model_validate work on the ORM row


class ChallengeCompletionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    challenge_id: int
    completion_date: date


class JournalCreate(BaseModel):
    """POST /journal body."""

    content: str = Field(min_length=1, max_length=2000)
    challenge_id: int | None = None


class JournalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    challenge_id: int | None
    content: str
    created_at: datetime

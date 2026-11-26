"""Mood check-in business logic."""

from datetime import date

from sqlalchemy.orm import Session

from app.repositories import mood_repository
from app.schemas.mood import MoodCreate, MoodListOut, MoodOut
from app.utils.enums import MOOD_VALENCE, Mood


def create_check_in(db: Session, *, user_id: int, data: MoodCreate) -> MoodOut:
    mood = Mood(data.mood)
    entry = mood_repository.create(
        db,
        user_id=user_id,
        mood=mood.value,
        valence_score=MOOD_VALENCE[mood],
        note=data.note,
    )
    return MoodOut.model_validate(entry)


def get_history(db: Session, *, user_id: int, limit: int, offset: int) -> MoodListOut:
    items, total = mood_repository.list_for_user(db, user_id=user_id, limit=limit, offset=offset)
    return MoodListOut(
        items=[MoodOut.model_validate(i) for i in items],
        total=total,
        limit=limit,
        offset=offset,
    )


def get_today_check_ins(db: Session, *, user_id: int) -> list[MoodOut]:
    entries = mood_repository.entries_for_day(db, user_id=user_id, day=date.today())
    return [MoodOut.model_validate(e) for e in entries]

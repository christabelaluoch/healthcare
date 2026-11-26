"""Mood repository — the only place that queries the mood_entries table."""

from sqlalchemy import func as sa_func
from sqlalchemy.orm import Session

from app.models.mood import MoodEntry


def create(db: Session, *, user_id: int, mood: str, valence_score: int, note: str | None) -> MoodEntry:
    entry = MoodEntry(
        user_id=user_id,
        mood=mood,
        valence_score=valence_score,
        note=note,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def list_for_user(
    db: Session, *, user_id: int, limit: int = 20, offset: int = 0
) -> tuple[list[MoodEntry], int]:
    """Paginated history, newest first. Returns (items, total)."""
    total = db.query(sa_func.count(MoodEntry.id)).filter(MoodEntry.user_id == user_id).scalar() or 0
    items = (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == user_id)
        .order_by(MoodEntry.created_at.desc(), MoodEntry.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def entries_for_day(db: Session, *, user_id: int, day) -> list[MoodEntry]:
    """All entries created on `day` (a date), newest first."""
    return (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == user_id, sa_func.date(MoodEntry.created_at) == day)
        .order_by(MoodEntry.created_at.desc())
        .all()
    )


def entries_since(db: Session, *, user_id: int, since) -> list[MoodEntry]:
    """All entries created on or after `since` (datetime), oldest first — for analytics."""
    return (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == user_id, MoodEntry.created_at >= since)
        .order_by(MoodEntry.created_at.asc())
        .all()
    )


def list_all_for_user(db: Session, *, user_id: int) -> list[MoodEntry]:
    """Every entry for the user, oldest first — for the 'All Time' insights window."""
    return (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == user_id)
        .order_by(MoodEntry.created_at.asc())
        .all()
    )

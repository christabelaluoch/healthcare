"""Admin repository — aggregate queries for the admin dashboard.

Privacy by design: returns aggregate counts only; never exposes individual
journal entries, mood notes, or chat contents.
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func as sa_func
from sqlalchemy.orm import Session

from app.models.chat import ChatMessage
from app.models.exercise import BreathingSession
from app.models.mood import MoodEntry
from app.models.plan import WellnessPlan
from app.models.resource import Resource
from app.models.user import User


def _count(db: Session, model, *filters) -> int:
    query = db.query(sa_func.count(model.id))
    if filters:
        query = query.filter(*filters)
    return query.scalar() or 0


def platform_stats(db: Session) -> dict:
    mood_distribution = dict(
        db.query(MoodEntry.mood, sa_func.count(MoodEntry.id))
        .group_by(MoodEntry.mood)
        .all()
    )
    return {
        "total_users": _count(db, User),
        "active_users": _count(db, User, User.is_active.is_(True)),
        "total_mood_entries": _count(db, MoodEntry),
        "total_chat_messages": _count(db, ChatMessage),
        "total_crisis_flags": _count(db, ChatMessage, ChatMessage.is_crisis_flag.is_(True)),
        "total_breathing_sessions": _count(db, BreathingSession),
        "total_plans_completed": _count(db, WellnessPlan, WellnessPlan.status == "completed"),
        "mood_distribution": mood_distribution,
    }


def list_users(
    db: Session, *, limit: int = 20, offset: int = 0
) -> tuple[list[User], int]:
    total = _count(db, User)
    items = (
        db.query(User)
        .order_by(User.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return items, total


def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def update_user(db: Session, user: User, *, is_active: bool | None, role: str | None) -> User:
    if is_active is not None:
        user.is_active = is_active
    if role is not None:
        user.role = role
    db.commit()
    db.refresh(user)
    return user


def create_resource(db: Session, **fields) -> Resource:
    resource = Resource(**fields)
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


def update_resource(db: Session, resource: Resource, changes: dict) -> Resource:
    for field, value in changes.items():
        setattr(resource, field, value)
    db.commit()
    db.refresh(resource)
    return resource


def delete_resource(db: Session, resource: Resource) -> None:
    db.delete(resource)
    db.commit()

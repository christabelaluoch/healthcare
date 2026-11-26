"""Mood check-in endpoints (Mood Check-In + Home screens)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.mood import MoodCreate, MoodListOut, MoodOut
from app.services import mood_service

router = APIRouter(prefix="/moods", tags=["moods"])


@router.post("", response_model=MoodOut, status_code=201)
def save_check_in(
    data: MoodCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MoodOut:
    """Save a mood check-in (with optional note)."""
    return mood_service.create_check_in(db, user_id=current_user.id, data=data)


@router.get("", response_model=MoodListOut)
def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MoodListOut:
    """Paginated mood history, newest first."""
    return mood_service.get_history(db, user_id=current_user.id, limit=limit, offset=offset)


@router.get("/today", response_model=list[MoodOut])
def get_today(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MoodOut]:
    """Today's check-ins — powers the Home screen greeting card."""
    return mood_service.get_today_check_ins(db, user_id=current_user.id)

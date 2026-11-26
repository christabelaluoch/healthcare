"""Daily challenge and gratitude journal endpoints (Home + journal)."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.challenge import (
    ChallengeCompletionOut,
    ChallengeTodayOut,
    JournalCreate,
    JournalOut,
)
from app.services import challenge_service

router = APIRouter(prefix="/challenges", tags=["challenges"])


@router.get("/today", response_model=ChallengeTodayOut)
def get_today_challenge(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChallengeTodayOut:
    """Today's rotating daily challenge + completion state."""
    return challenge_service.get_todays_challenge(db, user_id=current_user.id)


@router.post(
    "/{challenge_id}/complete",
    response_model=ChallengeCompletionOut,
    status_code=status.HTTP_201_CREATED,
)
def complete_challenge(
    challenge_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChallengeCompletionOut:
    """Mark today's challenge complete (idempotent per day)."""
    return challenge_service.complete_challenge(db, user_id=current_user.id, challenge_id=challenge_id)


# --- Gratitude journal (also challenge-driven) ---


@router.post("/journal", response_model=JournalOut, status_code=status.HTTP_201_CREATED)
def create_journal_entry(
    data: JournalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JournalOut:
    """Save a gratitude journal entry."""
    return challenge_service.create_journal_entry(db, user_id=current_user.id, data=data)


@router.get("/journal", response_model=list[JournalOut])
def list_journal(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[JournalOut]:
    """Journal history, newest first."""
    return challenge_service.list_journal(db, user_id=current_user.id, limit=limit, offset=offset)

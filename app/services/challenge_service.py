"""Daily challenge and gratitude journal business logic.

Today's challenge rotates deterministically through the seeded pool:
index = date.toordinal() % pool_size — no cron needed.
"""

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories import challenge_repository
from app.schemas.challenge import (
    ChallengeCompletionOut,
    ChallengeOut,
    ChallengeTodayOut,
    JournalCreate,
    JournalOut,
)


def get_todays_challenge(db: Session, *, user_id: int) -> ChallengeTodayOut:
    pool = challenge_repository.list_challenges(db)
    if not pool:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No challenges available yet",
        )
    challenge = pool[date.today().toordinal() % len(pool)]
    completed = (
        challenge_repository.get_completion(
            db,
            user_id=user_id,
            challenge_id=challenge.id,
            completion_date=date.today(),
        )
        is not None
    )
    out = ChallengeTodayOut.model_validate(challenge)
    out.completed_today = completed
    return out


def complete_challenge(
    db: Session, *, user_id: int, challenge_id: int
) -> ChallengeCompletionOut:
    challenge = challenge_repository.get_challenge(db, challenge_id)
    if challenge is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found")

    existing = challenge_repository.get_completion(
        db, user_id=user_id, challenge_id=challenge_id, completion_date=date.today()
    )
    if existing:  # idempotent — one completion per day
        return ChallengeCompletionOut.model_validate(existing)

    completion = challenge_repository.create_completion(
        db, user_id=user_id, challenge_id=challenge_id, completion_date=date.today()
    )
    return ChallengeCompletionOut.model_validate(completion)


def create_journal_entry(
    db: Session, *, user_id: int, data: JournalCreate
) -> JournalOut:
    if data.challenge_id is not None and challenge_repository.get_challenge(
        db, data.challenge_id
    ) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found")
    entry = challenge_repository.create_journal_entry(
        db, user_id=user_id, content=data.content, challenge_id=data.challenge_id
    )
    return JournalOut.model_validate(entry)


def list_journal(db: Session, *, user_id: int, limit: int, offset: int) -> list[JournalOut]:
    entries = challenge_repository.list_journal(
        db, user_id=user_id, limit=limit, offset=offset
    )
    return [JournalOut.model_validate(e) for e in entries]

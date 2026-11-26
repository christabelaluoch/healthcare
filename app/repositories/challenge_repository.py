"""Challenge & journal repository — the only place querying these tables."""

from datetime import date

from sqlalchemy.orm import Session

from app.models.challenge import ChallengeCompletion, DailyChallenge, JournalEntry


def list_challenges(db: Session) -> list[DailyChallenge]:
    return db.query(DailyChallenge).order_by(DailyChallenge.id.asc()).all()


def get_challenge(db: Session, challenge_id: int) -> DailyChallenge | None:
    return db.get(DailyChallenge, challenge_id)


def get_completion(
    db: Session, *, user_id: int, challenge_id: int, completion_date: date
) -> ChallengeCompletion | None:
    return (
        db.query(ChallengeCompletion)
        .filter(
            ChallengeCompletion.user_id == user_id,
            ChallengeCompletion.challenge_id == challenge_id,
            ChallengeCompletion.completion_date == completion_date,
        )
        .first()
    )


def create_completion(
    db: Session, *, user_id: int, challenge_id: int, completion_date: date
) -> ChallengeCompletion:
    completion = ChallengeCompletion(
        user_id=user_id,
        challenge_id=challenge_id,
        completion_date=completion_date,
    )
    db.add(completion)
    db.commit()
    db.refresh(completion)
    return completion


def create_journal_entry(
    db: Session, *, user_id: int, content: str, challenge_id: int | None
) -> JournalEntry:
    entry = JournalEntry(user_id=user_id, content=content, challenge_id=challenge_id)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def list_journal(db: Session, *, user_id: int, limit: int = 50, offset: int = 0) -> list[JournalEntry]:
    return (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user_id)
        .order_by(JournalEntry.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

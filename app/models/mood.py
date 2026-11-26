"""MoodEntry ORM model — the `mood_entries` table (Mood Check-In screen)."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MoodEntry(Base):
    __tablename__ = "mood_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    # Stored as the Mood enum value string, e.g. "happy", "overwhelmed"
    mood: Mapped[str] = mapped_column(String(20), nullable=False)
    # Numeric valence 1-5 cached at write time for fast analytics queries
    valence_score: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)  # "work stress, family..."
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True, nullable=False
    )

    def __repr__(self) -> str:
        return f"<MoodEntry id={self.id} user_id={self.user_id} mood={self.mood!r}>"

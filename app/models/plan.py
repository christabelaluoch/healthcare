"""Wellness plan ORM models — Your Personalized Plan screen.

A plan is generated daily from the user's latest mood; tasks are checkable
and progress is recomputed on every toggle.
"""

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class WellnessPlan(Base):
    __tablename__ = "wellness_plans"
    __table_args__ = (
        UniqueConstraint("user_id", "plan_date", name="uq_plan_user_date"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    plan_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    source_mood: Mapped[str | None] = mapped_column(String(20), nullable=True)
    progress_pct: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # "active" | "completed"
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    tasks: Mapped[list["PlanTask"]] = relationship(
        back_populates="plan", cascade="all, delete-orphan", order_by="PlanTask.position"
    )

    def __repr__(self) -> str:
        return f"<WellnessPlan id={self.id} user_id={self.user_id} date={self.plan_date}>"


class PlanTask(Base):
    __tablename__ = "plan_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_id: Mapped[int] = mapped_column(
        ForeignKey("wellness_plans.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    # e.g. "breathing" | "journal" | "break" | "social" | "resource" | "movement"
    task_type: Mapped[str] = mapped_column(String(30), default="general", nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    plan: Mapped[WellnessPlan] = relationship(back_populates="tasks")

    def __repr__(self) -> str:
        return f"<PlanTask id={self.id} title={self.title!r} done={self.is_completed}>"

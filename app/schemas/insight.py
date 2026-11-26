"""Insights Pydantic schemas (Mood Insights screen)."""

from datetime import date

from pydantic import BaseModel

from app.utils.enums import Mood


class TrendPoint(BaseModel):
    """One dot on the trend chart — a day with its average valence."""

    date: date
    average_valence: float
    dominant_mood: Mood | None = None


class MoodCount(BaseModel):
    mood: Mood
    count: int


class InsightSummaryOut(BaseModel):
    """GET /insights/summary response."""

    period: str
    total_entries: int
    average_valence: float
    streak_days: int
    trend_points: list[TrendPoint]
    distribution: list[MoodCount]
    insights: list[str]

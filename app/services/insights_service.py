"""Insights engine — rule-based analytics for the Mood Insights screen.

No ML involved: everything is computed from the user's mood entries on
read, matching the mockup insights like "You feel most calm in the
mornings" and "Stress increases on busy days".
"""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.orm import Session

from app.repositories import mood_repository
from app.schemas.insight import InsightSummaryOut, MoodCount, TrendPoint
from app.utils.enums import Mood

try:
    LOCAL_TZ = ZoneInfo("Africa/Nairobi")  # Kenya-first product
except ZoneInfoNotFoundError:  # pragma: no cover
    LOCAL_TZ = timezone.utc

_PERIODS: dict[str, timedelta] = {
    "week": timedelta(days=7),
    "month": timedelta(days=30),
}


def _ensure_aware(dt: datetime) -> datetime:
    """SQLite (tests) returns naive datetimes; PostgreSQL returns aware ones."""
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _local_dt(dt: datetime) -> datetime:
    return _ensure_aware(dt).astimezone(LOCAL_TZ)


def _local_date(dt: datetime) -> date:
    return _local_dt(dt).date()


def _hour_bucket(hour: int) -> str:
    if 5 <= hour < 12:
        return "mornings"
    if 12 <= hour < 18:
        return "afternoons"
    if 18 <= hour < 23:
        return "evenings"
    return "nights"


def compute_streak(entry_dates: set[date]) -> int:
    """Consecutive check-in days ending today (or yesterday if today has none yet)."""
    streak = 0
    day = date.today()
    if day not in entry_dates:
        day -= timedelta(days=1)
    while day in entry_dates:
        streak += 1
        day -= timedelta(days=1)
    return streak


def _dominant_mood(entries: list) -> Mood | None:
    if not entries:
        return None
    return Mood(Counter(e.mood for e in entries).most_common(1)[0][0])


def generate_insights(entries: list) -> list[str]:
    """Human-readable, rule-based insights (mockup style)."""
    if not entries:
        return ["Check in daily to unlock personal insights about your mood patterns."]

    insights: list[str] = []

    # 1. Overall positivity
    avg = sum(e.valence_score for e in entries) / len(entries)
    if avg >= 3.5:
        insights.append("You've been feeling positive this period! Keep up the great work.")

    # 2. Best time of day (needs >= 2 entries in a bucket)
    buckets: dict[str, list] = {}
    for e in entries:
        buckets.setdefault(_hour_bucket(_local_dt(e.created_at).hour), []).append(e)
    best_bucket: str | None = None
    best_avg = 0.0
    best_entries: list = []
    for bucket, bucket_entries in buckets.items():
        bucket_avg = sum(x.valence_score for x in bucket_entries) / len(bucket_entries)
        if len(bucket_entries) >= 2 and bucket_avg > best_avg:
            best_bucket, best_avg, best_entries = bucket, bucket_avg, bucket_entries
    if best_bucket is not None:
        mood = _dominant_mood(best_entries)
        if mood is not None:
            insights.append(f"You feel most {mood.value} in the {best_bucket}.")

    # 3. Weekday vs weekend stress
    stress = [e for e in entries if e.mood in (Mood.STRESSED.value, Mood.OVERWHELMED.value)]
    if len(stress) >= 3:
        weekday = sum(1 for e in stress if _local_dt(e.created_at).weekday() < 5)
        if weekday / len(stress) >= 0.6:
            insights.append("Stress tends to increase on busy weekdays.")
        else:
            insights.append("Your stressful moments often happen on weekends.")

    # 4. Engagement stat
    insights.append(f"You checked in {len(entries)} times this period.")
    return insights


def get_summary(db: Session, *, user_id: int, period: str) -> InsightSummaryOut:
    all_entries = mood_repository.list_all_for_user(db, user_id=user_id)

    if period == "all":
        entries = all_entries
    else:
        since = datetime.now(timezone.utc) - _PERIODS[period]
        entries = [e for e in all_entries if _ensure_aware(e.created_at) >= since]

    total = len(entries)
    average = round(sum(e.valence_score for e in entries) / total, 2) if total else 0.0
    streak = compute_streak({_local_date(e.created_at) for e in all_entries})

    # Trend points: one dot per active day
    by_date: dict[date, list] = {}
    for e in entries:
        by_date.setdefault(_local_date(e.created_at), []).append(e)
    trend_points = sorted(
        (
            TrendPoint(
                date=day,
                average_valence=round(
                    sum(x.valence_score for x in day_entries) / len(day_entries), 2
                ),
                dominant_mood=_dominant_mood(day_entries),
            )
            for day, day_entries in by_date.items()
        ),
        key=lambda p: p.date,
    )

    # Distribution: most frequent moods first
    distribution = [
        MoodCount(mood=Mood(mood), count=count)
        for mood, count in Counter(e.mood for e in entries).most_common()
    ]

    return InsightSummaryOut(
        period=period,
        total_entries=total,
        average_valence=average,
        streak_days=streak,
        trend_points=trend_points,
        distribution=distribution,
        insights=generate_insights(entries),
    )

"""Shared enums."""

from enum import Enum


class Mood(str, Enum):
    """Moods unifying the Home screen (great/okay/meh/sad/overwhelmed)
    and the Mood Check-In screen (happy/calm/anxious/sad/stressed/overwhelmed)."""

    GREAT = "great"
    HAPPY = "happy"
    CALM = "calm"
    OKAY = "okay"
    MEH = "meh"
    ANXIOUS = "anxious"
    SAD = "sad"
    STRESSED = "stressed"
    OVERWHELMED = "overwhelmed"


class InsightsPeriod(str, Enum):
    """Time windows for the Mood Insights screen tabs."""

    WEEK = "week"
    MONTH = "month"
    ALL = "all"


# Valence score (1-5) used for trend analytics in the Insights engine.
MOOD_VALENCE: dict[Mood, int] = {
    Mood.GREAT: 5,
    Mood.HAPPY: 5,
    Mood.CALM: 4,
    Mood.OKAY: 3,
    Mood.MEH: 2,
    Mood.ANXIOUS: 2,
    Mood.STRESSED: 2,
    Mood.SAD: 1,
    Mood.OVERWHELMED: 1,
}

"""SQLAlchemy ORM models (one module per domain, registered here).

Model modules are imported here so Alembic sees them via Base.metadata.
"""

from app.models.challenge import ChallengeCompletion, DailyChallenge, JournalEntry  # noqa: F401
from app.models.chat import ChatConversation, ChatMessage  # noqa: F401
from app.models.exercise import BreathingExercise, BreathingSession  # noqa: F401
from app.models.mood import MoodEntry  # noqa: F401
from app.models.plan import PlanTask, WellnessPlan  # noqa: F401
from app.models.resource import Favorite, Resource  # noqa: F401
from app.models.support import Helpline, SupportCenter  # noqa: F401
from app.models.user import User  # noqa: F401

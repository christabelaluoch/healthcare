"""Admin API Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.resource import ResourceOut
from app.utils.enums import Mood


class MoodCount(BaseModel):
    mood: Mood
    count: int


class AdminStatsOut(BaseModel):
    """GET /admin/stats — aggregate platform analytics only (privacy by design)."""

    total_users: int
    active_users: int
    total_mood_entries: int
    total_chat_messages: int
    total_crisis_flags: int
    total_breathing_sessions: int
    total_plans_completed: int
    mood_distribution: list[MoodCount]


class AdminUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    first_name: str | None
    last_name: str | None
    role: str
    is_active: bool
    created_at: datetime


class AdminUserListOut(BaseModel):
    items: list[AdminUserOut]
    total: int
    limit: int
    offset: int


class AdminUserUpdate(BaseModel):
    """PATCH /admin/users/{id} — deactivate/reactivate or change role."""

    is_active: bool | None = None
    role: str | None = Field(default=None, pattern="^(user|admin)$")


class ResourceCreate(BaseModel):
    """POST /admin/resources."""

    title: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    summary: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    icon: str = Field(default="book", max_length=50)
    read_minutes: int = Field(default=3, ge=1, le=60)


class ResourceUpdate(BaseModel):
    """PATCH /admin/resources/{id} — all fields optional."""

    title: str | None = Field(default=None, max_length=200)
    category: str | None = Field(default=None, max_length=50)
    summary: str | None = Field(default=None, max_length=255)
    content: str | None = None
    icon: str | None = Field(default=None, max_length=50)
    read_minutes: int | None = Field(default=None, ge=1, le=60)


class AdminResourceOut(ResourceOut):
    pass

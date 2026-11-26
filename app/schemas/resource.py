"""Wellness resource Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    summary: str
    content: str
    icon: str
    read_minutes: int
    created_at: datetime


class FavoriteStatusOut(BaseModel):
    resource_id: int
    favorited: bool

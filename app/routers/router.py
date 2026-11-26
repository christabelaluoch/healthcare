"""Aggregates all routers into a single api_router for main.py."""

from fastapi import APIRouter

from app.routers import (
    admin,
    auth,
    challenges,
    chat,
    exercises,
    health,
    insights,
    moods,
    plans,
    resources,
    support,
    users,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(moods.router)
api_router.include_router(insights.router)
api_router.include_router(exercises.router)
api_router.include_router(resources.router)
api_router.include_router(chat.router)
api_router.include_router(plans.router)
api_router.include_router(challenges.router)
api_router.include_router(support.router)
api_router.include_router(admin.router)

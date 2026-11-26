"""Wellness resource endpoints (Wellness Resources + Favorites screens).

NOTE: static routes (`/favorites`) are declared before `/{resource_id}` so
FastAPI matches them correctly.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.resource import FavoriteStatusOut, ResourceOut
from app.services import resource_service

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get("", response_model=list[ResourceOut])
def list_resources(
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ResourceOut]:
    """Wellness article library, optionally filtered by category."""
    return resource_service.list_resources(db, category)


@router.get("/favorites", response_model=list[ResourceOut])
def list_favorites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResourceOut]:
    """Articles the user has saved (the Favorites feature)."""
    return resource_service.list_favorites(db, user_id=current_user.id)


@router.get("/{resource_id}", response_model=ResourceOut)
def get_resource(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ResourceOut:
    """One article with full content."""
    return resource_service.get_resource(db, resource_id)


@router.post(
    "/{resource_id}/favorite",
    response_model=FavoriteStatusOut,
    status_code=status.HTTP_201_CREATED,
)
def add_favorite(
    resource_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FavoriteStatusOut:
    """Save an article to the user's favorites (idempotent)."""
    return resource_service.add_favorite(db, user_id=current_user.id, resource_id=resource_id)


@router.delete("/{resource_id}/favorite", status_code=status.HTTP_204_NO_CONTENT)
def remove_favorite(
    resource_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Remove an article from the user's favorites (idempotent)."""
    resource_service.remove_favorite(db, user_id=current_user.id, resource_id=resource_id)

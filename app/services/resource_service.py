"""Wellness resource business logic (reading articles, managing favorites)."""

from sqlalchemy.orm import Session

from app.repositories import resource_repository
from app.schemas.resource import FavoriteStatusOut, ResourceOut


def list_resources(db: Session, category: str | None = None) -> list[ResourceOut]:
    return [
        ResourceOut.model_validate(r) for r in resource_repository.list_resources(db, category)
    ]


def get_resource(db: Session, resource_id: int) -> ResourceOut:
    return ResourceOut.model_validate(resource_repository.get_resource(db, resource_id))


def list_favorites(db: Session, *, user_id: int) -> list[ResourceOut]:
    return [ResourceOut.model_validate(r) for r in resource_repository.list_favorites(db, user_id=user_id)]


def add_favorite(db: Session, *, user_id: int, resource_id: int) -> FavoriteStatusOut:
    resource_repository.get_resource(db, resource_id)  # 404 if missing
    resource_repository.add_favorite(db, user_id=user_id, resource_id=resource_id)
    return FavoriteStatusOut(resource_id=resource_id, favorited=True)


def remove_favorite(db: Session, *, user_id: int, resource_id: int) -> None:
    resource_repository.get_resource(db, resource_id)  # 404 if missing
    resource_repository.remove_favorite(db, user_id=user_id, resource_id=resource_id)

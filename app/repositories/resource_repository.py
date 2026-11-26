"""Resource repository — the only place that queries resources/favorites tables."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.resource import Favorite, Resource


def list_resources(db: Session, category: str | None = None) -> list[Resource]:
    query = db.query(Resource)
    if category:
        query = query.filter(Resource.category == category)
    return query.order_by(Resource.id.asc()).all()


def get_resource(db: Session, resource_id: int) -> Resource:
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found",
        )
    return resource


def get_by_title(db: Session, title: str) -> Resource | None:
    return db.query(Resource).filter(Resource.title == title).first()


def create_resource(db: Session, **fields) -> Resource:
    resource = Resource(**fields)
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


def list_favorites(db: Session, *, user_id: int) -> list[Resource]:
    return (
        db.query(Resource)
        .join(Favorite, Favorite.resource_id == Resource.id)
        .filter(Favorite.user_id == user_id)
        .order_by(Favorite.id.desc())  # insertion order (most recently saved first)
        .all()
    )


def is_favorite(db: Session, *, user_id: int, resource_id: int) -> bool:
    return (
        db.query(Favorite)
        .filter(Favorite.user_id == user_id, Favorite.resource_id == resource_id)
        .first()
        is not None
    )


def add_favorite(db: Session, *, user_id: int, resource_id: int) -> None:
    if is_favorite(db, user_id=user_id, resource_id=resource_id):
        return  # already favorited — idempotent
    db.add(Favorite(user_id=user_id, resource_id=resource_id))
    db.commit()


def remove_favorite(db: Session, *, user_id: int, resource_id: int) -> None:
    db.query(Favorite).filter(
        Favorite.user_id == user_id, Favorite.resource_id == resource_id
    ).delete()
    db.commit()

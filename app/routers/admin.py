"""Admin endpoints — platform stats, user management, content CRUD.

All routes require an admin role. Stats are aggregate-only: private user
content (journals, mood notes, chats) is never exposed, per the
architecture's privacy-by-design rules.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin
from app.models.resource import Resource
from app.models.user import User
from app.repositories import admin_repository
from app.schemas.admin import (
    AdminStatsOut,
    AdminUserListOut,
    AdminUserOut,
    AdminUserUpdate,
    ResourceCreate,
    ResourceUpdate,
)
from app.schemas.resource import ResourceOut
from app.utils.enums import Mood

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsOut)
def get_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> AdminStatsOut:
    """Aggregate platform analytics for the admin dashboard."""
    stats = admin_repository.platform_stats(db)
    stats["mood_distribution"] = sorted(
        (
            {"mood": Mood(mood), "count": count}
            for mood, count in stats["mood_distribution"].items()
        ),
        key=lambda mc: mc["count"],
        reverse=True,
    )
    return AdminStatsOut(**stats)


@router.get("/users", response_model=AdminUserListOut)
def list_users(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> AdminUserListOut:
    """Paginated user list with basic profile info."""
    items, total = admin_repository.list_users(db, limit=limit, offset=offset)
    return AdminUserListOut(
        items=[AdminUserOut.model_validate(u) for u in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.patch("/users/{user_id}", response_model=AdminUserOut)
def update_user(
    user_id: int,
    data: AdminUserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> AdminUserOut:
    """Deactivate/reactivate a user or change their role.

    Admins cannot deactivate themselves (lock-out protection).
    """
    user = admin_repository.get_user(db, user_id)
    if user.id == admin.id and data.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own account",
        )
    updated = admin_repository.update_user(db, user, is_active=data.is_active, role=data.role)
    return AdminUserOut.model_validate(updated)


# --- Content management (resources shown; same pattern extends to other content) ---


@router.post("/resources", response_model=ResourceOut, status_code=status.HTTP_201_CREATED)
def create_resource(
    data: ResourceCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> ResourceOut:
    resource = admin_repository.create_resource(db, **data.model_dump())
    return ResourceOut.model_validate(resource)


@router.patch("/resources/{resource_id}", response_model=ResourceOut)
def update_resource(
    resource_id: int,
    data: ResourceUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> ResourceOut:
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    changes = data.model_dump(exclude_unset=True)
    updated = admin_repository.update_resource(db, resource, changes)
    return ResourceOut.model_validate(updated)


@router.delete("/resources/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource(
    resource_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> None:
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    admin_repository.delete_resource(db, resource)

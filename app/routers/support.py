"""Support endpoints (Support & Help screen).

Crisis lines and centers are read-only, seeded content.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.repositories import support_repository
from app.schemas.support import HelplineOut, SupportCenterOut

router = APIRouter(prefix="/support", tags=["support"])


@router.get("/helplines", response_model=list[HelplineOut])
def list_helplines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[HelplineOut]:
    """Crisis lines — 112, Befrienders Kenya 1199, and friends."""
    return [HelplineOut.model_validate(h) for h in support_repository.list_helplines(db)]


@router.get("/centers", response_model=list[SupportCenterOut])
def list_centers(
    city: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SupportCenterOut]:
    """Support center directory, optionally filtered by city."""
    return [
        SupportCenterOut.model_validate(c)
        for c in support_repository.list_centers(db, city)
    ]

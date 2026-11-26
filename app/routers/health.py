"""Health check endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.deps import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict:
    """Liveness probe — service is running."""
    return {"status": "ok", "service": "mindcare-api"}


@router.get("/health/db")
def database_health_check(db: Session = Depends(get_db)) -> dict:
    """Readiness probe — verifies the database connection works."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "error",
                "database": "unreachable",
                "hint": "Check DATABASE_URL credentials in .env",
                "reason": str(exc.orig).split("\n")[0] if exc.orig else str(exc),
            },
        ) from exc
    return {"status": "ok", "database": "reachable"}

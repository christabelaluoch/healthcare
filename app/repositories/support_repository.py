"""Support repository — the only place querying helplines/support_centers."""

from sqlalchemy.orm import Session

from app.models.support import Helpline, SupportCenter


def list_helplines(db: Session) -> list[Helpline]:
    return db.query(Helpline).order_by(Helpline.id.asc()).all()


def list_centers(db: Session, city: str | None = None) -> list[SupportCenter]:
    query = db.query(SupportCenter)
    if city:
        query = query.filter(SupportCenter.city == city)
    return query.order_by(SupportCenter.id.asc()).all()


def get_by_name_helpline(db: Session, name: str) -> Helpline | None:
    return db.query(Helpline).filter(Helpline.name == name).first()


def get_by_name_center(db: Session, name: str) -> SupportCenter | None:
    return db.query(SupportCenter).filter(SupportCenter.name == name).first()

"""Authentication business logic: registration, login, token issuing/refresh."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core import security
from app.models.user import User
from app.repositories import user_repository
from app.schemas.user import Token, UserCreate


def register_user(db: Session, data: UserCreate) -> User:
    if user_repository.get_by_email(db, data.email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )
    return user_repository.create(
        db,
        email=data.email,
        hashed_password=security.hash_password(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
    )


def authenticate(db: Session, *, email: str, password: str) -> User:
    user = user_repository.get_by_email(db, email)
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if user is None or not user.is_active:
        raise invalid
    if not security.verify_password(password, user.hashed_password):
        raise invalid
    return user


def issue_tokens(user: User) -> Token:
    subject = str(user.id)
    return Token(
        access_token=security.create_access_token(subject),
        refresh_token=security.create_refresh_token(subject),
    )


def refresh_tokens(db: Session, refresh_token: str) -> Token:
    payload = security.decode_token(refresh_token)
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if payload is None or payload.get("type") != "refresh" or payload.get("sub") is None:
        raise invalid

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise invalid from None

    user = user_repository.get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise invalid
    return issue_tokens(user)

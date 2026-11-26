"""Database engine and session factory."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # validate connections before use
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

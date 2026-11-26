"""
Shiksha Nigrani - Database Connection & Session Management
SQLAlchemy 2.0 Declarative Engine with transaction control.
"""
import uuid
from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine, DateTime, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session, DeclarativeBase, Mapped, mapped_column
from app.core.config import settings

# Engine setup
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Common Base class for all Shiksha Nigrani entities."""
    pass


class TimestampMixin:
    """Provides created_at and updated_at tracking for auditability."""
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


def get_db() -> Generator[Session, None, None]:
    """FastAPI database dependency providing a request-scoped session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

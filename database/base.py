"""SQLAlchemy engine, session factory, and declarative Base.

PostgreSQL only. No multi-backend abstraction.
DATABASE_URL must be set in environment.

Engine is lazily initialized on first use so that GCP Secret Manager secrets
can be loaded into os.environ before any connection is attempted.

Phase 26A: Added async support - exports both sync and async versions.
For async operations, import from database.async_base.
"""

import os
from typing import Generator

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

_engine: Engine | None = None
_SessionLocal: sessionmaker | None = None


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


def _get_engine() -> Engine:
    global _engine, _SessionLocal
    if _engine is None:
        database_url = os.getenv("DATABASE_URL", "")
        
        # If no DATABASE_URL set, use SQLite for development
        if not database_url:
            database_url = "sqlite:///./cyber_ronin.db"
            connect_args = {"check_same_thread": False}
        else:
            connect_args = {}
        
        _engine = create_engine(
            database_url,
            pool_pre_ping=True,
            connect_args=connect_args,
        )
        _SessionLocal = sessionmaker(
            bind=_engine,
            autocommit=False,
            autoflush=False,
        )
    return _engine


def get_session_factory() -> sessionmaker:
    _get_engine()  # ensure initialized
    assert _SessionLocal is not None
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: yields a SQLAlchemy session, closes on exit."""
    factory = get_session_factory()
    db = factory()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# Phase 26A: Async SQLAlchemy exports (backward compatibility)
# ============================================================================
# These exports allow gradual migration - existing sync code continues to work,
# new async code can import from here or directly from database.async_base

def get_async_db():
    """Get async database dependency.
    
    Returns the async dependency from database.async_base.
    Import directly from database.async_base for type hints.
    """
    from database.async_base import get_async_db as _get_async_db
    return _get_async_db


def close_engine() -> None:
    """Close the sync engine. Call on application shutdown."""
    global _engine, _SessionLocal
    if _engine is not None:
        _engine.dispose()
        _engine = None
        _SessionLocal = None


__all__ = [
    "Base",
    "get_db",
    "get_session_factory",
    "get_async_db",
    "close_engine",
]

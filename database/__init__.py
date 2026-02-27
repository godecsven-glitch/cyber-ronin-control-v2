"""Database layer — SQLAlchemy + PostgreSQL.

Phase 26A: Added async SQLAlchemy support with asyncpg driver.

Exports:
    Sync (backward compatible):
        Base - Declarative base for ORM models
        get_db - FastAPI dependency for sync sessions
        get_session_factory - Get the sync session factory
        
    Async (Phase 26A):
        AsyncBase - Declarative base for async ORM (same metadata)
        get_async_db - FastAPI dependency for async sessions
        get_async_session_factory - Get the async session factory (call to get factory)
        close_async_engine - Cleanup on shutdown

Migration:
    For async operations:
        from database.async_base import get_async_db, get_async_session_factory
        factory = get_async_session_factory()
        async with factory() as session:
            ...
        
    For backward compatibility, sync operations remain unchanged:
        from database.base import get_db
"""

# Sync exports (backward compatible)
from database.base import (
    Base,
    get_db,
    get_session_factory,
    close_engine,
)

# Async exports (Phase 26A)
from database.async_base import (
    AsyncBase,
    get_async_db,
    get_async_session_factory,
    close_async_engine,
)

__all__ = [
    # Sync
    "Base",
    "get_db",
    "get_session_factory",
    "close_engine",
    # Async
    "AsyncBase",
    "get_async_db",
    "get_async_session_factory",
    "close_async_engine",
]

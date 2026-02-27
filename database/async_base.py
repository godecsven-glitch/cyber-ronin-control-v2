"""Async SQLAlchemy engine, session factory, and declarative Base.

PostgreSQL only with asyncpg driver.
DATABASE_URL must be set in environment (or defaults to local dev URL).

Engine is lazily initialized on first use so that GCP Secret Manager secrets
can be loaded into os.environ before any connection is attempted.

Usage:
    from database.async_base import get_async_session_factory, get_async_db
    
    factory = get_async_session_factory()
    async with factory() as session:
        result = await session.execute(select(CallSheet))
        
    # Or in FastAPI:
    @router.get("/items")
    async def list_items(db: AsyncSession = Depends(get_async_db)):
        result = await db.execute(select(Item))
        return result.scalars().all()
"""

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

# Import the synchronous Base to ensure model compatibility
from database.base import Base

_async_engine: AsyncEngine | None = None
_AsyncSessionLocal: async_sessionmaker[AsyncSession] | None = None


class AsyncBase(DeclarativeBase):
    """Declarative base for async ORM models (same metadata as sync Base)."""
    pass


# Share metadata with sync Base for model compatibility
AsyncBase.metadata = Base.metadata


def _get_async_database_url() -> str:
    """Get async database URL, converting sync URL to async format if needed."""
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/cyber_ronin",
    )
    
    # Convert sync driver URLs to asyncpg
    # postgresql:// -> postgresql+asyncpg://
    # postgresql+psycopg2:// -> postgresql+asyncpg://
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif database_url.startswith("postgresql+psycopg2://"):
        database_url = database_url.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)
    
    return database_url


def _get_async_engine() -> AsyncEngine:
    """Get or create the async engine (lazy initialization)."""
    global _async_engine, _AsyncSessionLocal
    
    if _async_engine is None:
        database_url = _get_async_database_url()
        
        _async_engine = create_async_engine(
            database_url,
            pool_pre_ping=True,     # verify connection health before use
            pool_size=5,
            max_overflow=10,
            echo=False,             # Set to True for SQL debugging
        )
        
        _AsyncSessionLocal = async_sessionmaker(
            bind=_async_engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,  # Prevent detached instance errors in async
            class_=AsyncSession,
        )
    
    return _async_engine


def get_async_session_factory() -> async_sessionmaker[AsyncSession]:
    """Get the async session factory, ensuring engine is initialized."""
    _get_async_engine()
    assert _AsyncSessionLocal is not None
    return _AsyncSessionLocal


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yields an async SQLAlchemy session.
    
    Usage:
        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_async_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    factory = get_async_session_factory()
    async with factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def close_async_engine() -> None:
    """Close the async engine and dispose of all connections.
    
    Call this on application shutdown.
    """
    global _async_engine, _AsyncSessionLocal
    
    if _async_engine is not None:
        await _async_engine.dispose()
        _async_engine = None
        _AsyncSessionLocal = None


# Convenience alias - use get_async_session_factory() directly
# Example:
#   factory = get_async_session_factory()
#   async with factory() as session:
#       ...
AsyncSessionLocal = get_async_session_factory

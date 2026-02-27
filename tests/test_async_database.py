"""Tests for async SQLAlchemy integration — Phase 26A.

These tests verify the async database infrastructure works correctly.
Run with: pytest tests/test_async_database.py -v
"""

import pytest
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.async_base import (
    get_async_db,
    get_async_session_factory,
)
from database.models import CallSheet


pytestmark = pytest.mark.asyncio


@pytest.fixture(autouse=True)
async def cleanup_async_engine():
    """Cleanup async engine after each test to prevent event loop issues."""
    yield
    # Close the async engine to clean up connections
    from database.async_base import close_async_engine
    await close_async_engine()


class TestAsyncSessionFactory:
    """Test the async session factory and basic operations."""
    
    async def test_get_async_session_factory(self):
        """Test that async session factory can be created."""
        factory = get_async_session_factory()
        assert factory is not None
        
        # Create a session using the factory
        async with factory() as session:
            assert isinstance(session, AsyncSession)
    
    async def test_async_session_lifecycle(self):
        """Test async session context manager works correctly."""
        factory = get_async_session_factory()
        async with factory() as session:
            # Session should be active
            assert session.is_active
            
        # Session should be closed after context exit
        # (no exception means success)


class TestAsyncCallSheetOperations:
    """Test async CRUD operations on CallSheet model."""
    
    async def test_create_call_sheet(self):
        """Test creating a call sheet with async session."""
        factory = get_async_session_factory()
        async with factory() as session:
            # Create a new call sheet
            cs = CallSheet(
                production_id=f"test-prod-{uuid.uuid4().hex[:8]}",
                shooting_day_id="day-1",
            )
            session.add(cs)
            await session.commit()
            await session.refresh(cs)
            
            # Verify it was created
            assert cs.id is not None
            assert cs.production_id.startswith("test-prod-")
            assert cs.version == 1
            
            # Cleanup
            await session.delete(cs)
            await session.commit()
    
    async def test_get_call_sheet_by_id(self):
        """Test retrieving a call sheet by ID."""
        factory = get_async_session_factory()
        async with factory() as session:
            # Create
            cs = CallSheet(
                production_id="test-get-by-id",
                shooting_day_id="day-1",
            )
            session.add(cs)
            await session.commit()
            await session.refresh(cs)
            
            # Retrieve using new session to avoid cache
            cs_id = cs.id
            
        async with factory() as session:
            result = await session.execute(
                select(CallSheet).where(CallSheet.id == cs_id)
            )
            retrieved = result.scalar_one_or_none()
            
            assert retrieved is not None
            assert retrieved.id == cs_id
            assert retrieved.production_id == "test-get-by-id"
            
            # Cleanup
            await session.delete(retrieved)
            await session.commit()
    
    async def test_query_call_sheets(self):
        """Test querying call sheets with filters."""
        factory = get_async_session_factory()
        async with factory() as session:
            # Create test data
            prod_id = f"test-query-{uuid.uuid4().hex[:8]}"
            cs1 = CallSheet(production_id=prod_id, shooting_day_id="day-1")
            cs2 = CallSheet(production_id=prod_id, shooting_day_id="day-2")
            session.add_all([cs1, cs2])
            await session.commit()
            
            # Query
            result = await session.execute(
                select(CallSheet)
                .where(CallSheet.production_id == prod_id)
                .order_by(CallSheet.shooting_day_id)
            )
            sheets = result.scalars().all()
            
            assert len(sheets) == 2
            assert sheets[0].shooting_day_id == "day-1"
            assert sheets[1].shooting_day_id == "day-2"
            
            # Cleanup
            for cs in sheets:
                await session.delete(cs)
            await session.commit()


class TestAsyncService:
    """Test the async CallSheetService."""
    
    async def test_async_service_create(self):
        """Test creating a call sheet via async service."""
        from backend.services.call_sheet_service_async import AsyncCallSheetService
        
        service = AsyncCallSheetService()
        factory = get_async_session_factory()
        async with factory() as session:
            cs = await service.create(
                session,
                production_id=f"async-service-{uuid.uuid4().hex[:8]}",
                shooting_day_id="day-1",
            )
            
            assert cs.id is not None
            assert cs.version == 1
            
            # Cleanup
            await session.delete(cs)
            await session.commit()
    
    async def test_async_service_get(self):
        """Test getting a call sheet via async service."""
        from backend.services.call_sheet_service_async import AsyncCallSheetService
        
        service = AsyncCallSheetService()
        factory = get_async_session_factory()
        async with factory() as session:
            # Create
            cs = await service.create(session, "test-get", "day-1")
            cs_id = cs.id
            
            # Get
            retrieved = await service.get(session, cs_id)
            assert retrieved is not None
            assert retrieved.id == cs_id
            
            # Get non-existent
            not_found = await service.get(session, uuid.uuid4())
            assert not_found is None
            
            # Cleanup
            await session.delete(cs)
            await session.commit()


class TestAsyncAuth:
    """Test async authentication dependencies."""
    
    async def test_get_async_db_dependency(self):
        """Test that get_async_db works as a FastAPI dependency."""
        # Simulate FastAPI dependency injection
        gen = get_async_db()
        session = await gen.__anext__()
        
        assert isinstance(session, AsyncSession)
        assert session.is_active
        
        # Clean up
        try:
            await gen.__anext__()
        except StopAsyncIteration:
            pass


# Skip integration tests if no database is available
@pytest.fixture
def skip_if_no_db():
    """Skip test if database is not available."""
    import os
    if os.getenv("SKIP_DB_TESTS"):
        pytest.skip("Database tests disabled (SKIP_DB_TESTS set)")


# Mark all tests to skip if no DB
@pytest.mark.usefixtures("skip_if_no_db")
class TestAsyncDatabaseIntegration:
    """Integration tests requiring a real database connection."""
    
    async def test_connection_pool(self):
        """Test that connection pooling works correctly."""
        import asyncio
        
        factory = get_async_session_factory()
        
        async def create_sheet(index: int):
            async with factory() as session:
                cs = CallSheet(
                    production_id=f"pool-test-{index}",
                    shooting_day_id="day-1",
                )
                session.add(cs)
                await session.commit()
                return cs.id
        
        # Create multiple sheets concurrently
        ids = await asyncio.gather(*[create_sheet(i) for i in range(5)])
        assert len(ids) == 5
        assert len(set(ids)) == 5  # All unique
        
        # Cleanup
        async with factory() as session:
            for cs_id in ids:
                cs = await session.get(CallSheet, cs_id)
                if cs:
                    await session.delete(cs)
            await session.commit()

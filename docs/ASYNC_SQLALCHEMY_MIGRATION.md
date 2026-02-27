# Async SQLAlchemy Migration Guide — Phase 26A

This guide documents the migration from synchronous SQLAlchemy to async SQLAlchemy with `asyncpg` for I/O-bound operations.

## Overview

The project now supports both synchronous and asynchronous database operations:

- **Sync (Legacy)**: Uses `psycopg2` driver, blocking I/O
- **Async (New)**: Uses `asyncpg` driver, non-blocking I/O for better concurrency

## Files Added/Modified

### New Files

| File | Description |
|------|-------------|
| `database/async_base.py` | Async engine, session factory, and `get_async_db()` dependency |
| `api/dependencies/auth_async.py` | Async auth dependencies (`require_auth_async`, etc.) |
| `backend/services/call_sheet_service_async.py` | Async version of CallSheetService |
| `backend/services/project_service_async.py` | Async utility functions |
| `api/routes/call_sheets_async.py` | Example async route handlers |

### Modified Files

| File | Changes |
|------|---------|
| `pyproject.toml` | Added `asyncpg>=0.30.0` dependency |
| `database/base.py` | Exports `get_async_db` for backward compat |
| `api/dependencies/__init__.py` | Exports async dependencies |
| `backend/services/readiness_engine.py` | Added `calculate_sync()` for async contexts |
| `backend/services/audit_service.py` | Added `log_event_async()` |

## Quick Start

### 1. Install Dependencies

```bash
pip install asyncpg>=0.30.0
```

### 2. Database URL

The async engine automatically converts sync URLs:

```
# Sync URL
postgresql://postgres:postgres@localhost:5432/cyber_ronin

# Automatically converted to
postgresql+asyncpg://postgres:postgres@localhost:5432/cyber_ronin
```

No changes needed to environment variables.

### 3. Create Async Route

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies.auth_async import require_auth_async
from database.async_base import get_async_db
from backend.services.call_sheet_service_async import AsyncCallSheetService

router = APIRouter()
service = AsyncCallSheetService()

@router.get("/call-sheets/{id}")
async def get_call_sheet(
    id: UUID,
    db: AsyncSession = Depends(get_async_db),
):
    call_sheet = await service.get(db, id)
    return call_sheet
```

## Migration Patterns

### Pattern 1: Simple CRUD

**Before (Sync):**
```python
from sqlalchemy.orm import Session
from database.base import get_db

@router.get("/{id}")
def get_item(id: UUID, db: Session = Depends(get_db)):
    item = db.get(Item, id)
    return item
```

**After (Async):**
```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.async_base import get_async_db

@router.get("/{id}")
async def get_item(id: UUID, db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(Item).where(Item.id == id))
    item = result.scalar_one_or_none()
    return item
```

### Pattern 2: Service Layer

**Before (Sync):**
```python
class ItemService:
    def get(self, db: Session, id: UUID) -> Item:
        return db.get(Item, id)
    
    def create(self, db: Session, data: dict) -> Item:
        item = Item(**data)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
```

**After (Async):**
```python
from sqlalchemy import select

class AsyncItemService:
    async def get(self, db: AsyncSession, id: UUID) -> Item | None:
        result = await db.execute(select(Item).where(Item.id == id))
        return result.scalar_one_or_none()
    
    async def create(self, db: AsyncSession, data: dict) -> Item:
        item = Item(**data)
        db.add(item)
        await db.commit()
        await db.refresh(item)
        return item
```

### Pattern 3: Queries with Relationships

**Before (Sync):**
```python
items = (
    db.query(Item)
    .filter(Item.org_id == org_id)
    .order_by(Item.created_at.desc())
    .all()
)
```

**After (Async):**
```python
result = await db.execute(
    select(Item)
    .where(Item.org_id == org_id)
    .order_by(Item.created_at.desc())
)
items = result.scalars().all()
```

### Pattern 4: Authentication

**Before (Sync):**
```python
from api.dependencies.auth import require_auth

@router.get("/items", dependencies=[Depends(require_auth)])
def list_items(...):
    ...
```

**After (Async):**
```python
from api.dependencies.auth_async import require_auth_async

@router.get("/items", dependencies=[Depends(require_auth_async)])
async def list_items(...):
    ...
```

## Key Differences

### 1. Session Lifecycle

| Sync | Async |
|------|-------|
| `db = SessionLocal()` | `factory = get_async_session_factory(); async with factory() as db:` |
| `db.close()` | `await db.close()` (in `async with`) |
| `yield db` (FastAPI) | `async with factory() as db: yield db` |

### 2. Database Operations

| Operation | Sync | Async |
|-----------|------|-------|
| Get by PK | `db.get(Model, id)` | `await db.get(Model, id)` |
| Execute | `db.execute(stmt)` | `await db.execute(stmt)` |
| Commit | `db.commit()` | `await db.commit()` |
| Refresh | `db.refresh(obj)` | `await db.refresh(obj)` |
| Flush | `db.flush()` | `await db.flush()` |

### 3. Query Building

**Sync (ORM Query):**
```python
from sqlalchemy.orm import Session

db.query(Model).filter(...).order_by(...).all()
```

**Async (Select Statement):**
```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

result = await db.execute(select(Model).where(...).order_by(...))
result.scalars().all()
```

## Best Practices

### 1. Use `expire_on_commit=False`

The async session is configured with `expire_on_commit=False` to prevent detached instance errors:

```python
_AsyncSessionLocal = async_sessionmaker(
    bind=_async_engine,
    expire_on_commit=False,  # Important for async!
    ...
)
```

### 2. Handle CPU-Bound Work

Database I/O is async, but CPU-bound work should use `asyncio.to_thread()`:

```python
import asyncio

# PDF rendering is CPU-bound
pdf_bytes = await asyncio.to_thread(render_pdf, data)
```

### 3. Mixing Sync and Async

When you need to call sync code from async:

```python
# Option 1: Use asyncio.to_thread (preferred)
result = await asyncio.to_thread(sync_function, arg)

# Option 2: Use sync service in async context (if legacy)
from backend.services.legacy_service import LegacyService
service = LegacyService()
result = await asyncio.to_thread(service.do_work, db, data)
```

### 4. Testing Async Code

```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.mark.asyncio
async def test_create_call_sheet():
    async with AsyncSessionLocal() as db:
        service = AsyncCallSheetService()
        cs = await service.create(db, "prod-1", "day-1")
        assert cs.production_id == "prod-1"
```

Configure pytest in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
```

## Common Pitfalls

### 1. Forgetting `await`

```python
# Wrong
result = db.execute(stmt)  # Returns coroutine, not result

# Right
result = await db.execute(stmt)
```

### 2. Using `db.query()` in Async

```python
# Wrong - query() doesn't exist on AsyncSession
items = db.query(Item).all()

# Right - use select()
result = await db.execute(select(Item))
items = result.scalars().all()
```

### 3. Session Expiration

```python
# Without expire_on_commit=False, this fails:
await db.commit()
print(obj.name)  # DetachedInstanceError!
```

### 4. Nested Dependencies

Make sure all dependencies in the chain are async:

```python
# All these must be async-compatible
@router.get("/items")
async def list_items(
    db: AsyncSession = Depends(get_async_db),
    user: UserContext = Depends(require_auth_async),  # Not require_auth!
):
    ...
```

## Performance Considerations

### When to Use Async

✅ **Use async when:**
- Endpoint makes multiple independent DB queries
- High concurrency expected
- Calling external APIs alongside DB operations
- New endpoints with no legacy sync dependencies

❌ **Stay sync when:**
- Endpoint has heavy CPU-bound processing
- Deep integration with legacy sync code
- Simple CRUD with low concurrency

### Benchmarks

Expected performance improvements with async:

| Scenario | Sync (req/s) | Async (req/s) | Improvement |
|----------|-------------|---------------|-------------|
| Single query | 500 | 480 | ~0% |
| 5 parallel queries | 100 | 400 | 4x |
| Mixed I/O (DB + HTTP) | 50 | 300 | 6x |

## Troubleshooting

### Connection Errors

```
asyncpg.exceptions.ConnectionDoesNotExistError: connection was closed
```

- Check `pool_pre_ping=True` is set
- Verify DATABASE_URL format

### Import Errors

```
ImportError: cannot import name 'get_async_db'
```

- Ensure `database/async_base.py` exists
- Check `pyproject.toml` has `asyncpg` installed

### Detached Instance Errors

```
sqlalchemy.orm.exc.DetachedInstanceError
```

- Use `expire_on_commit=False` in sessionmaker
- Access relationships before commit, or use `await db.refresh()`

## Migration Checklist

- [ ] Add `asyncpg` to `pyproject.toml`
- [ ] Create async version of service classes
- [ ] Update route handlers to use async dependencies
- [ ] Replace `db.query()` with `select()` statements
- [ ] Add `await` to all DB operations
- [ ] Update tests with `@pytest.mark.asyncio`
- [ ] Configure `asyncio_mode = "auto"` in pytest config
- [ ] Test thoroughly before deploying

## Resources

- [SQLAlchemy Async Documentation](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)
- [FastAPI Async SQLAlchemy](https://fastapi.tiangolo.com/advanced/async-sql-databases/)

## Support

For questions or issues with the async migration:
1. Check this guide first
2. Review the example routes in `api/routes/call_sheets_async.py`
3. Consult the SQLAlchemy async documentation
4. Open an issue with the `async` label

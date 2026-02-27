"""API dependencies package.

Phase 26A: Added async database and auth support.

Exports:
    Sync (backward compatible):
        get_db - Synchronous database session dependency
        require_auth - Dual JWT/API key auth (sync)
        require_role - Role-based access control (sync)
        
    Async (new):
        get_async_db - Asynchronous database session dependency
        require_auth_async - Dual JWT/API key auth (async)
        require_role_async - Role-based access control (async)

Migration:
    For new async routes, import from the async modules directly:
        from database.async_base import get_async_db
        from api.dependencies.auth_async import require_auth_async
"""

# Sync exports (backward compatible)
from database.base import get_db

from api.dependencies.auth import (
    get_current_user,
    require_auth,
    require_role,
    require_org_admin_or_owner,
)

# Async exports (Phase 26A)
from database.async_base import get_async_db

from api.dependencies.auth_async import (
    get_current_user_async,
    require_auth_async,
    require_api_key_async,
    require_role_async,
    require_org_admin_or_owner_async,
)

__all__ = [
    # Sync
    "get_db",
    "get_current_user",
    "require_auth",
    "require_role",
    "require_org_admin_or_owner",
    # Async
    "get_async_db",
    "get_current_user_async",
    "require_auth_async",
    "require_api_key_async",
    "require_role_async",
    "require_org_admin_or_owner_async",
]

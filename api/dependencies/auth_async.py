"""Async FastAPI auth dependencies for Phase 26A.

These are async versions of the auth dependencies that work with
async database sessions. Use these for async route handlers.

Migration pattern:
    # Sync (existing)
    from api.dependencies.auth import require_auth
    
    @router.get("/items")
    def list_items(db: Session = Depends(get_db)):
        ...

    # Async (new)
    from api.dependencies.auth_async import require_auth_async
    from database.async_base import get_async_db
    
    @router.get("/items")
    async def list_items(db: AsyncSession = Depends(get_async_db)):
        ...
"""

import logging
import uuid
from dataclasses import dataclass

from fastapi import BackgroundTasks, Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from core.auth import UserContext, extract_user_context
from core.config import get_config
from core.constants import TIER_ENTERPRISE
from database.async_base import get_async_db

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Role ordering — higher index = more privilege
# ---------------------------------------------------------------------------
_ROLE_ORDER = ["member", "project_lead", "org_admin", "executive", "owner"]


def _role_rank(role: str) -> int:
    try:
        return _ROLE_ORDER.index(role)
    except ValueError:
        return 0


# ---------------------------------------------------------------------------
# Permission checks (shared with sync version)
# ---------------------------------------------------------------------------

def can_publish(role: str) -> bool:
    """OWNER and org_admin can publish. member/project_lead cannot."""
    return role in ("owner", "org_admin", "executive")


def can_manage_members(role: str) -> bool:
    """Only OWNER can manage org membership."""
    return role == "owner"


def can_view_org_index(role: str) -> bool:
    """OWNER, org_admin, and executive can view org readiness index."""
    return role in ("owner", "org_admin", "executive")


# ---------------------------------------------------------------------------
# get_current_user_async — strict JWT Bearer only
# ---------------------------------------------------------------------------

def get_current_user_async(request: Request) -> UserContext:
    """Extract and validate JWT Bearer token (no DB required).

    Raises:
        HTTPException 401: missing or invalid token
    """
    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide JWT in Authorization: Bearer <token>.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization[7:].strip()
    try:
        ctx = extract_user_context(token)
    except JWTError as exc:
        logger.debug("JWT validation failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return ctx


# ---------------------------------------------------------------------------
# require_auth_async — dual-auth: JWT first, API key fallback
# ---------------------------------------------------------------------------

async def require_auth_async(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
) -> UserContext | None:
    """Accept either JWT Bearer or X-API-Key (async version).

    Tries JWT first. Falls back to API key if no Bearer header present.
    Sets request.state.org_id + request.state.org_tier for tier enforcement
    middleware compatibility.

    Returns:
        UserContext if JWT path, None if API key path.

    Raises:
        HTTPException 401/403: if authentication fails on both paths.
    """
    authorization = request.headers.get("Authorization", "")
    if authorization.startswith("Bearer "):
        # JWT path
        token = authorization[7:].strip()
        try:
            ctx = extract_user_context(token)
        except JWTError as exc:
            logger.debug("JWT validation failed in require_auth_async: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Set request.state for downstream middleware (tier enforcement)
        request.state.org_id = ctx.org_id
        request.state.org_tier = ctx.tier
        request.state.user_id = ctx.user_id
        return ctx

    # API key fallback — use async version
    await require_api_key_async(request, background_tasks, db)
    return None


# ---------------------------------------------------------------------------
# require_api_key_async — async API key authentication
# ---------------------------------------------------------------------------

API_KEY_HEADER = "X-API-Key"


async def require_api_key_async(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession,
) -> None:
    """FastAPI dependency to enforce API key authentication (async version).

    On success, sets on request.state:
        org_id: uuid.UUID | None  — None in dev/static-key mode
        org_tier: str             — "enterprise" in dev/static-key mode, else from DB

    Raises:
        HTTPException: 401 if key missing, 403 if key invalid or org suspended
    """
    import hashlib
    
    from sqlalchemy import select
    
    from database.models import ApiKey, Organization

    config = get_config()

    # Path 1: No API key configured in env (dev bypass)
    if not config.has_api_key():
        if config.is_production():
            logger.error(
                "Authentication misconfiguration: API key not set in production"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication system misconfigured",
            )
        logger.debug("Authentication bypassed: no API key configured (development mode)")
        request.state.org_id = None
        request.state.org_tier = TIER_ENTERPRISE
        return

    # Extract key from header
    provided_key = request.headers.get(API_KEY_HEADER)

    if not provided_key:
        logger.warning(
            "Authentication failed: missing API key header",
            extra={"client_host": request.client.host if request.client else "unknown"},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide API key in X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # Path 2: Static env var match (backward compat)
    if _secure_compare(provided_key, config.api_key):
        logger.debug("Authentication successful (static key)")
        request.state.org_id = None
        request.state.org_tier = TIER_ENTERPRISE
        return

    # Path 3: DB key lookup (async)
    key_hash = hashlib.sha256(provided_key.encode()).hexdigest()

    result = await db.execute(
        select(ApiKey).where(
            ApiKey.key_hash == key_hash,
            ApiKey.is_active.is_(True)
        )
    )
    api_key_row = result.scalar_one_or_none()

    if api_key_row is None:
        logger.warning(
            "Authentication failed: key not found in DB",
            extra={"client_host": request.client.host if request.client else "unknown"},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key.",
        )

    # Get org (async)
    result = await db.execute(
        select(Organization).where(Organization.id == api_key_row.org_id)
    )
    org = result.scalar_one_or_none()

    if org is None or org.status == "suspended":
        logger.warning(
            "Authentication failed: org not found or suspended",
            extra={"org_id": str(api_key_row.org_id)},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization is suspended or does not exist.",
        )

    request.state.org_id = org.id
    request.state.org_tier = org.tier

    # Non-blocking last_used_at update (fire and forget via background task)
    api_key_id = api_key_row.id
    background_tasks.add_task(_update_last_used_async, api_key_id)

    logger.debug(
        "Authentication successful (DB key)",
        extra={"org_id": str(org.id), "tier": org.tier},
    )


def _update_last_used_async(api_key_id: uuid.UUID) -> None:
    """Update api_keys.last_used_at in a fresh session (background task).
    
    This runs synchronously in a background task (background_tasks.add_task
doesn't support async functions directly).
    """
    from datetime import datetime, timezone
    
    from sqlalchemy.orm import Session
    
    from database.base import get_session_factory
    from database.models import ApiKey as ApiKeyModel

    factory = get_session_factory()
    db = factory()
    try:
        row = db.get(ApiKeyModel, api_key_id)
        if row:
            row.last_used_at = datetime.now(timezone.utc)
            db.commit()
    except Exception as exc:
        logger.debug("Failed to update last_used_at for api key: %s", exc)
    finally:
        db.close()


def _secure_compare(a: str, b: str | None) -> bool:
    """Constant-time string comparison to prevent timing attacks."""
    if b is None:
        return False
    if len(a) != len(b):
        return False

    result = 0
    for x, y in zip(a, b):
        result |= ord(x) ^ ord(y)

    return result == 0


# ---------------------------------------------------------------------------
# require_role_async — minimum role gate
# ---------------------------------------------------------------------------

def require_role_async(minimum_role: str):
    """Return a FastAPI dependency that enforces a minimum role (async version).

    Usage:
        @router.post("/publish", dependencies=[Depends(require_role_async("org_admin"))])
    """
    def _check(ctx: UserContext = Depends(get_current_user_async)) -> UserContext:
        if _role_rank(ctx.role) < _role_rank(minimum_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{minimum_role}' or higher is required for this action.",
            )
        return ctx
    return _check


def require_org_admin_or_owner_async(
    ctx: UserContext = Depends(get_current_user_async),
) -> UserContext:
    """Restrict access to owner and org_admin — explicit whitelist (async version).

    executive is intentionally rejected even though it outranks org_admin.
    """
    if ctx.role not in ("owner", "org_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role 'org_admin' or 'owner' is required for this action.",
        )
    return ctx

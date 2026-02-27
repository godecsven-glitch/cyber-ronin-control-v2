"""FastAPI auth dependencies for Phase 23A.

Three dependency functions:

  get_current_user()   — strict JWT-only. Returns UserContext.
                         Raises 401 if no/invalid Bearer token.

  require_api_key()    — unchanged API key path (re-exported from middleware
                         for convenience). Raises 401/403 on failure.

  require_auth()       — dual-auth: tries JWT Bearer first, falls back to
                         X-API-Key. Sets request.state for downstream use.
                         Raises 401 if neither is present/valid.
                         Returns UserContext | None (None = API key path).

Role permission helpers:
  require_role(minimum_role)  — raises 403 if caller's role is insufficient.

Permission matrix:
  OWNER      → all actions
  org_admin  → publish, view org index (no manage members)
  member     → view only
  project_lead, executive → treated as member for Phase 23A gating
"""

import logging
import uuid
from dataclasses import dataclass

from fastapi import BackgroundTasks, Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy.orm import Session

from core.auth import UserContext, extract_user_context
from core.config import get_config
from core.constants import TIER_ENTERPRISE
from database.base import get_db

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
# Permission checks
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
# get_current_user — strict JWT Bearer only
# ---------------------------------------------------------------------------

def get_current_user(request: Request) -> UserContext:
    """Extract and validate JWT Bearer token.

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
# require_auth — dual-auth: JWT first, API key fallback
# ---------------------------------------------------------------------------

def require_auth(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> UserContext | None:
    """Accept either JWT Bearer or X-API-Key.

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
            logger.debug("JWT validation failed in require_auth: %s", exc)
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

    # API key fallback — import here to avoid circular dependency
    from api.middleware.auth import require_api_key
    require_api_key(request, background_tasks, db)
    return None


# ---------------------------------------------------------------------------
# require_role — minimum role gate
# ---------------------------------------------------------------------------

def require_role(minimum_role: str):
    """Return a FastAPI dependency that enforces a minimum role.

    Usage:
        @router.post("/publish", dependencies=[Depends(require_role("org_admin"))])
    """
    def _check(ctx: UserContext = Depends(get_current_user)) -> UserContext:
        if _role_rank(ctx.role) < _role_rank(minimum_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{minimum_role}' or higher is required for this action.",
            )
        return ctx
    return _check


def require_org_admin_or_owner(
    ctx: UserContext = Depends(get_current_user),
) -> UserContext:
    """Restrict access to owner and org_admin — explicit whitelist.

    executive is intentionally rejected even though it outranks org_admin in the
    role ordering (_ROLE_ORDER puts executive above org_admin). Org governance
    controls are owner/admin only.

    Use this instead of require_role("org_admin") wherever executive must be blocked.
    """
    if ctx.role not in ("owner", "org_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role 'org_admin' or 'owner' is required for this action.",
        )
    return ctx

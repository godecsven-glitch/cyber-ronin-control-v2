"""API Key authentication middleware with org resolution.

Phase 22 upgrade: API keys are looked up in the api_keys DB table.
The static CYBER_RONIN_API_KEY env var path is preserved for backward
compatibility with dev mode and all existing tests.

Execution path:
  1. No API key configured (dev mode) → allow, set org_id=None, tier=enterprise
  2. Provided key matches static env var → allow (backward compat), set org_id=None, tier=enterprise
  3. Key not in static env var → hash and look up in DB:
       - Not found or inactive → 403
       - Org suspended → 403
       - Found → set request.state.org_id + org_tier
"""

import hashlib
import logging

from fastapi import BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from core.config import get_config
from core.constants import TIER_ENTERPRISE
from database.base import get_db
from database.models import ApiKey, Organization

logger = logging.getLogger(__name__)

# Header name for API key
API_KEY_HEADER = "X-API-Key"


def require_api_key(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> None:
    """FastAPI dependency to enforce API key authentication and org resolution.

    On success, sets on request.state:
        org_id: uuid.UUID | None  — None in dev/static-key mode
        org_tier: str             — "enterprise" in dev/static-key mode, else from DB

    Raises:
        HTTPException: 401 if key missing, 403 if key invalid or org suspended
    """
    config = get_config()

    # ------------------------------------------------------------------ #
    # Path 1: No API key configured in env (dev bypass)                   #
    # ------------------------------------------------------------------ #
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

    # ------------------------------------------------------------------ #
    # Path 2: Static env var match (backward compat — dev / test mode)    #
    # ------------------------------------------------------------------ #
    if _secure_compare(provided_key, config.api_key):
        logger.debug("Authentication successful (static key)")
        request.state.org_id = None
        request.state.org_tier = TIER_ENTERPRISE
        return

    # ------------------------------------------------------------------ #
    # Path 3: DB key lookup                                               #
    # ------------------------------------------------------------------ #
    key_hash = hashlib.sha256(provided_key.encode()).hexdigest()

    api_key_row = (
        db.query(ApiKey)
        .filter(ApiKey.key_hash == key_hash, ApiKey.is_active.is_(True))
        .first()
    )

    if api_key_row is None:
        logger.warning(
            "Authentication failed: key not found in DB",
            extra={"client_host": request.client.host if request.client else "unknown"},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key.",
        )

    org = db.get(Organization, api_key_row.org_id)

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

    # Non-blocking last_used_at update (fire and forget)
    api_key_id = api_key_row.id
    background_tasks.add_task(_update_last_used, api_key_id)

    logger.debug(
        "Authentication successful (DB key)",
        extra={"org_id": str(org.id), "tier": org.tier},
    )


def _update_last_used(api_key_id: object) -> None:
    """Update api_keys.last_used_at in a fresh session (background task)."""
    from datetime import datetime, timezone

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

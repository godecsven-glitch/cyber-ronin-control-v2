"""Tier-based feature gate and monthly cap enforcement.

Executes AFTER require_api_key (reads request.state.org_id + org_tier).
Executes BEFORE rate limiting.

Raises:
    TierFeatureError (403): Feature not available on the org's tier.
    TierLimitError   (402): Monthly publish cap exceeded for the org's tier.

Dev/test mode: when org_id is None (static key / dev bypass), all checks
are skipped. This ensures backward compat with all pre-Phase-22 tests.
"""

import logging
from datetime import datetime, timezone

from fastapi import Depends, Request
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.middleware.auth import require_api_key
from core.constants import (
    TIER_ENTERPRISE,
    TIER_MONTHLY_PUBLISH_CAPS,
    TIER_PRO_REQUIRED_PATH_FRAGMENTS,
)
from core.exceptions import TierFeatureError, TierLimitError
from database.base import get_db
from database.models import UsageLog

logger = logging.getLogger(__name__)


def require_tier(
    request: Request,
    _auth: None = Depends(require_api_key),   # enforce ordering
    db: Session = Depends(get_db),
) -> None:
    """FastAPI dependency: enforce tier-based feature access and monthly caps.

    Must be declared AFTER require_api_key in the router dependency list.
    By taking _auth as a Depends(require_api_key), FastAPI guarantees auth
    runs first regardless of declaration order.

    Raises:
        TierFeatureError: 403 if the path is gated behind a higher tier.
        TierLimitError:   402 if the org has exceeded its monthly publish cap.
    """
    org_id = getattr(request.state, "org_id", None)
    org_tier = getattr(request.state, "org_tier", TIER_ENTERPRISE)

    # Dev / static-key mode: no org → all checks bypassed
    if org_id is None:
        return

    path = request.url.path

    # ------------------------------------------------------------------ #
    # 1. Feature gate check                                                #
    # ------------------------------------------------------------------ #
    if _requires_pro(path) and org_tier == "free":
        feature = _identify_feature(path)
        logger.info(
            "Tier gate: FREE org blocked on %s", path,
            extra={"org_id": str(org_id), "feature": feature},
        )
        raise TierFeatureError(tier=org_tier, feature=feature)

    # ------------------------------------------------------------------ #
    # 2. Monthly publish cap check (only on publish endpoints)             #
    # ------------------------------------------------------------------ #
    if _is_publish_endpoint(request):
        cap = TIER_MONTHLY_PUBLISH_CAPS.get(org_tier, TIER_MONTHLY_PUBLISH_CAPS[TIER_ENTERPRISE])
        monthly_count = _count_monthly_publishes(db, org_id)
        if monthly_count >= cap:
            logger.info(
                "Tier cap: org %s hit monthly publish cap %d (tier=%s)",
                str(org_id), cap, org_tier,
            )
            raise TierLimitError(tier=org_tier, resource_type="publish", cap=cap)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _requires_pro(path: str) -> bool:
    """Return True if the path requires PRO or above."""
    return any(fragment in path for fragment in TIER_PRO_REQUIRED_PATH_FRAGMENTS)


def _identify_feature(path: str) -> str:
    """Return a human-readable feature name from the path fragment."""
    for fragment in TIER_PRO_REQUIRED_PATH_FRAGMENTS:
        if fragment in path:
            return fragment.lstrip("/")
    return "this feature"


def _is_publish_endpoint(request: Request) -> bool:
    """True if this request is a publish action (POST .../publish)."""
    return (
        request.method == "POST"
        and request.url.path.endswith("/publish")
    )


def _count_monthly_publishes(db: Session, org_id: object) -> int:
    """Count usage_log entries for 'publish' resource_type in the current UTC month."""
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    count = (
        db.query(func.count(UsageLog.id))
        .filter(
            UsageLog.org_id == org_id,
            UsageLog.resource_type == "publish",
            UsageLog.timestamp_utc >= month_start,
        )
        .scalar()
    )
    return count or 0

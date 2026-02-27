"""Org Alert API — Phase 23C.

Endpoints:
  GET  /orgs/{org_id}/alerts                          — paginated list
  POST /orgs/{org_id}/alerts/{alert_id}/acknowledge   — acknowledge an alert

Rules enforced here:
  - No DELETE endpoint.
  - No UPDATE of severity or reason.
  - No auto-resolve on score improvement.
  - Cannot acknowledge twice (409 if already acknowledged).
  - Alerts created only by org_readiness_service — never inside GET routes.

Permission: owner and org_admin only (executive explicitly rejected).

Phase 23E: timezone resolved from user + org, passed to OrgAlertResponse.from_model().
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_org_admin_or_owner
from api.models.org_alert_schemas import (
    AlertAcknowledgeRequest,
    OrgAlertListResponse,
    OrgAlertResponse,
)
from backend.services.audit_service import log_event
from core.auth import UserContext
from core.timezone_resolver import resolve_timezone
from database.base import get_db
from database.models import OrgAlert, Organization, User

router = APIRouter(
    prefix="/orgs",
    tags=["org-alerts"],
)

_MAX_PAGE_SIZE = 100


def _resolve_tz(db: Session, ctx: UserContext) -> str:
    """Resolve display timezone for a request context."""
    user = db.get(User, ctx.user_id) if ctx.user_id else None
    org = db.get(Organization, ctx.org_id) if ctx.org_id else None
    return resolve_timezone(project=None, user=user, org=org)


# ---------------------------------------------------------------------------
# GET /orgs/{org_id}/alerts
# ---------------------------------------------------------------------------

@router.get(
    "/{org_id}/alerts",
    response_model=OrgAlertListResponse,
)
def list_org_alerts(
    org_id: uuid.UUID,
    severity: str | None = Query(None, description="Filter by severity (e.g. CRITICAL)"),
    acknowledged: bool | None = Query(None, description="true = only acked, false = only unacked"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=_MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgAlertListResponse:
    """Return paginated org alerts, DESC by trigger timestamp.

    Does NOT create alerts — read-only.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation.",
        )

    tz = _resolve_tz(db, ctx)

    q = db.query(OrgAlert).filter(OrgAlert.org_id == org_id)

    if severity is not None:
        q = q.filter(OrgAlert.severity == severity)

    if acknowledged is True:
        q = q.filter(OrgAlert.ack_timestamp_utc.isnot(None))
    elif acknowledged is False:
        q = q.filter(OrgAlert.ack_timestamp_utc.is_(None))

    total = q.count()
    items = (
        q.order_by(OrgAlert.trigger_timestamp_utc.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return OrgAlertListResponse(
        items=[OrgAlertResponse.from_model(r, tz) for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ---------------------------------------------------------------------------
# POST /orgs/{org_id}/alerts/{alert_id}/acknowledge
# ---------------------------------------------------------------------------

@router.post(
    "/{org_id}/alerts/{alert_id}/acknowledge",
    response_model=OrgAlertResponse,
)
def acknowledge_alert(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    body: AlertAcknowledgeRequest,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgAlertResponse:
    """Acknowledge an org alert.

    Sets ack_timestamp_utc + acknowledged_by. Optionally stores a mitigation note.
    Emits ALERT_ACKNOWLEDGED audit event.

    Raises 404 if alert not found.
    Raises 409 if already acknowledged.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only manage your own organisation's alerts.",
        )

    tz = _resolve_tz(db, ctx)
    alert = db.get(OrgAlert, alert_id)

    if alert is None or alert.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found.",
        )

    if alert.ack_timestamp_utc is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Alert is already acknowledged.",
        )

    alert.ack_timestamp_utc = datetime.now(timezone.utc)
    alert.acknowledged_by = str(ctx.user_id)
    if body.note is not None:
        alert.mitigation_note = body.note

    log_event(
        db,
        org_id=org_id,
        actor_id=ctx.user_id,
        action_type="ALERT_ACKNOWLEDGED",
        entity_type="ALERT",
        entity_id=alert.id,
        metadata={
            "severity": alert.severity,
            "reason": alert.reason,
            "acknowledged_by": str(ctx.user_id),
        },
    )

    db.commit()
    db.refresh(alert)
    return OrgAlertResponse.from_model(alert, tz)

"""Org Readiness Index API — Phase 23B.

Endpoints:
  POST /orgs/{org_id}/readiness/calculate  — trigger calculation, return snapshot
  GET  /orgs/{org_id}/readiness/latest     — latest snapshot (404 if none)
  GET  /orgs/{org_id}/readiness/history    — paginated history DESC
  GET  /orgs/{org_id}/readiness/trend      — delta between last two snapshots

Permission model:
  Allowed:  owner, org_admin
  Rejected: executive, project_lead, member

  NOTE: require_org_admin_or_owner (from api.dependencies.auth) uses an explicit
  whitelist — executive is rejected even though it outranks org_admin in role
  ordering. See api/dependencies/auth.py for rationale.

Cross-org access:
  Callers may only query their own org. ctx.org_id != org_id → 403.

Recalculation rules:
  - Only POST /calculate triggers a new snapshot.
  - GET endpoints never recalculate — they query existing snapshots only.

Phase 23E: timezone resolved from user + org, passed to from_model().
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_org_admin_or_owner
from api.models.org_readiness_schemas import (
    OrgReadinessHistoryResponse,
    OrgReadinessSnapshotResponse,
    OrgReadinessTrendResponse,
)
from backend.services.org_readiness_service import calculate_org_readiness
from core.auth import UserContext
from core.timezone_resolver import resolve_timezone
from database.base import get_db
from database.models import Organization, OrgReadinessSnapshot, User

router = APIRouter(
    prefix="/orgs",
    tags=["org-readiness"],
)

_MAX_PAGE_SIZE = 100


def _resolve_tz(db: Session, ctx: UserContext) -> str:
    """Resolve display timezone for a request context."""
    user = db.get(User, ctx.user_id) if ctx.user_id else None
    org = db.get(Organization, ctx.org_id) if ctx.org_id else None
    return resolve_timezone(project=None, user=user, org=org)


# ---------------------------------------------------------------------------
# POST /orgs/{org_id}/readiness/calculate
# ---------------------------------------------------------------------------

@router.post(
    "/{org_id}/readiness/calculate",
    response_model=OrgReadinessSnapshotResponse,
    status_code=status.HTTP_200_OK,
)
def calculate_readiness(
    org_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgReadinessSnapshotResponse:
    """Trigger org readiness calculation and store a new snapshot.

    Creates an immutable snapshot derived from all call sheets in the org.
    Also emits an ORG_READINESS_SNAPSHOT_CREATED audit event.
    Use this endpoint for manual recalculation and in tests.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only calculate readiness for your own organisation.",
        )

    tz = _resolve_tz(db, ctx)
    snapshot = calculate_org_readiness(db, org_id=org_id, actor_id=ctx.user_id)
    return OrgReadinessSnapshotResponse.from_model(snapshot, tz)


# ---------------------------------------------------------------------------
# GET /orgs/{org_id}/readiness/latest
# ---------------------------------------------------------------------------

@router.get(
    "/{org_id}/readiness/latest",
    response_model=OrgReadinessSnapshotResponse,
)
def get_readiness_latest(
    org_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgReadinessSnapshotResponse:
    """Return the most recent org readiness snapshot.

    Does NOT trigger recalculation. Returns 404 if no snapshot exists yet.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation.",
        )

    row = (
        db.query(OrgReadinessSnapshot)
        .filter(OrgReadinessSnapshot.org_id == org_id)
        .order_by(OrgReadinessSnapshot.timestamp_utc.desc())
        .first()
    )

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No org readiness snapshot found. Trigger /calculate first.",
        )

    tz = _resolve_tz(db, ctx)
    return OrgReadinessSnapshotResponse.from_model(row, tz)


# ---------------------------------------------------------------------------
# GET /orgs/{org_id}/readiness/history
# ---------------------------------------------------------------------------

@router.get(
    "/{org_id}/readiness/history",
    response_model=OrgReadinessHistoryResponse,
)
def get_readiness_history(
    org_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=_MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgReadinessHistoryResponse:
    """Return paginated org readiness snapshot history (DESC by calculated_at)."""
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation.",
        )

    q = db.query(OrgReadinessSnapshot).filter(
        OrgReadinessSnapshot.org_id == org_id
    )

    total = q.count()
    items = (
        q.order_by(OrgReadinessSnapshot.timestamp_utc.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    tz = _resolve_tz(db, ctx)
    return OrgReadinessHistoryResponse(
        items=[OrgReadinessSnapshotResponse.from_model(r, tz) for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ---------------------------------------------------------------------------
# GET /orgs/{org_id}/readiness/trend
# ---------------------------------------------------------------------------

@router.get(
    "/{org_id}/readiness/trend",
    response_model=OrgReadinessTrendResponse,
)
def get_readiness_trend(
    org_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> OrgReadinessTrendResponse:
    """Return trend between the two most recent snapshots.

    Returns 404 if no snapshot exists.
    previous_score and delta are None when fewer than two snapshots exist.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation.",
        )

    rows = (
        db.query(OrgReadinessSnapshot)
        .filter(OrgReadinessSnapshot.org_id == org_id)
        .order_by(OrgReadinessSnapshot.timestamp_utc.desc())
        .limit(2)
        .all()
    )

    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No org readiness snapshot found. Trigger /calculate first.",
        )

    current = rows[0]
    current_score = round(current.readiness_score)

    if len(rows) == 2:
        previous = rows[1]
        previous_score = round(previous.readiness_score)
        delta = current_score - previous_score
        previous_state: str | None = previous.state
    else:
        previous_score = None
        delta = None
        previous_state = None

    return OrgReadinessTrendResponse(
        current_score=current_score,
        previous_score=previous_score,
        delta=delta,
        state=current.state,
        previous_state=previous_state,
    )

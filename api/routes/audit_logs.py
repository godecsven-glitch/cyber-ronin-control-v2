"""Audit log read-only API (Phase 23D / Phase 26B).

GET /orgs/{org_id}/audit-logs
  - Paginated (page + page_size, max 100 per page)
  - Filterable by entity_type and/or action_type
  - Sorted by created_at DESC
  - Role gate: org_admin minimum (owner automatically passes via rank ordering)
  - Callers may only query their own organisation's audit log

GET /orgs/{org_id}/events  (Phase 26B)
  - Unified view across AuditLog + CallSheetEvent tables
  - Filterable by actor_id, event_type, object_type, start_date, end_date
  - Paginated (25 per page default, max 100)

Phase 23E: timezone resolved from user + org, passed to AuditLogResponse.from_model().
"""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_role
from api.models.audit_schemas import (
    AuditLogListResponse,
    AuditLogResponse,
    UnifiedEventListResponse,
    UnifiedEventResponse,
)
from backend.services import audit_service
from core.auth import UserContext
from core.timezone_resolver import resolve_timezone
from database.base import get_db
from database.models import AuditLog, Organization, User

router = APIRouter(
    prefix="/orgs",
    tags=["audit-logs"],
)

_MAX_PAGE_SIZE = 100


@router.get("/{org_id}/audit-logs", response_model=AuditLogListResponse)
def list_audit_logs(
    org_id: uuid.UUID,
    entity_type: str | None = Query(None, description="Filter by entity type"),
    action_type: str | None = Query(None, description="Filter by action type"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=_MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_role("org_admin")),
) -> AuditLogListResponse:
    """Return paginated audit log entries for an organisation.

    Access restricted to org_admin and owner. Callers may only query their
    own org — cross-org access is rejected with 403.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation's audit log.",
        )

    # Resolve display timezone: user preference → org default → UTC
    user = db.get(User, ctx.user_id) if ctx.user_id else None
    org = db.get(Organization, ctx.org_id) if ctx.org_id else None
    tz = resolve_timezone(project=None, user=user, org=org)

    q = db.query(AuditLog).filter(AuditLog.org_id == org_id)

    if entity_type is not None:
        q = q.filter(AuditLog.entity_type == entity_type)
    if action_type is not None:
        q = q.filter(AuditLog.action_type == action_type)

    total = q.count()
    items = (
        q.order_by(AuditLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return AuditLogListResponse(
        items=[AuditLogResponse.from_model(row, tz) for row in items],
        total=total,
        page=page,
        page_size=page_size,
    )


# ── Phase 26B — Unified event feed ──────────────────────────────────────────

_MAX_EVENTS_PAGE_SIZE = 100


@router.get("/{org_id}/events", response_model=UnifiedEventListResponse)
def list_org_events(
    org_id: uuid.UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=_MAX_EVENTS_PAGE_SIZE),
    actor_id: Optional[str] = Query(None, description="Filter by actor UUID"),
    event_type: Optional[str] = Query(None, description="Filter by event/action type"),
    object_type: Optional[str] = Query(None, description="Filter by object type"),
    start_date: Optional[datetime] = Query(None, description="Filter created_at >= start_date"),
    end_date: Optional[datetime] = Query(None, description="Filter created_at <= end_date"),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_role("org_admin")),
) -> UnifiedEventListResponse:
    """Unified, paginated event feed across AuditLog and CallSheetEvent.

    Accessible to org_admin and owner within their own organisation.
    """
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only query your own organisation's events.",
        )

    actor_uuid: Optional[uuid.UUID] = None
    if actor_id:
        try:
            actor_uuid = uuid.UUID(actor_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid actor_id: must be a valid UUID.",
            )

    items, total = audit_service.get_org_events(
        db,
        org_id,
        page=page,
        page_size=page_size,
        actor_id=actor_uuid,
        event_type=event_type,
        object_type=object_type,
        start_date=start_date,
        end_date=end_date,
    )

    return UnifiedEventListResponse(
        items=[
            UnifiedEventResponse(
                id=e.id,
                created_at=e.created_at,
                actor_id=e.actor_id,
                action=e.action,
                object_type=e.object_type,
                object_id=e.object_id,
                details=e.details,
                source=e.source,
            )
            for e in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )

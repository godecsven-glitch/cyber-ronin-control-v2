"""Audit service — append-only governance event log.

The single entry point is log_event(). Contract:
  - INSERT only. No update(). No delete(). No service method for modification.
  - No return value.
  - Fail loudly on insert failure — never swallow exceptions.
  - actor_id=None for system-triggered events (background jobs, expiry checks,
    automated threshold triggers). Human actions should carry the actor's user_id.

Callers are responsible for committing the session. log_event() adds the entry
to the current transaction via flush() — the caller's db.commit() atomically
persists both the business action and the audit entry. If the business
transaction rolls back, the audit entry also rolls back (correct behaviour).

Integration points — use these action_type / entity_type constants:
  ROLE_CHANGED                       → entity_type "ORG_MEMBER"
  DOCUMENT_STATUS_CHANGED            → entity_type "DOCUMENT"
  DOCUMENT_ARCHIVED                  → entity_type "DOCUMENT"
  PROJECT_READINESS_SNAPSHOT_CREATED → entity_type "PROJECT"
  ORG_READINESS_SNAPSHOT_CREATED     → entity_type "ORGANIZATION"  (Phase 23B)
  ALERT_CREATED                      → entity_type "ALERT"          (Phase 23C)
  ALERT_ACKNOWLEDGED                 → entity_type "ALERT"          (Phase 23C)

Phase 26A adds log_event_async() — async version for use with AsyncSession.
Phase 26B adds get_org_events() — unified read across AuditLog + CallSheetEvent.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import AuditLog, CallSheetEvent

# Safety cap: max rows fetched per table per get_org_events() call.
# Prevents memory issues on large datasets while keeping pagination correct
# for page sizes ≤ 100. Increase if deeper history is needed.
_FETCH_LIMIT = 2_000


@dataclass
class UnifiedEvent:
    """Normalised event row spanning AuditLog + CallSheetEvent tables.

    Fields:
        id          — string UUID of the source row
        created_at  — UTC datetime
        actor_id    — string UUID of the actor, or None for system events
        action      — action_type (AuditLog) or event_type (CallSheetEvent)
        object_type — entity_type (AuditLog) or "CALL_SHEET" (CallSheetEvent)
        object_id   — string UUID of the affected entity
        details     — metadata_json (AuditLog) or {} (CallSheetEvent)
        source      — "audit_log" | "call_sheet_event"
    """

    id: str
    created_at: datetime
    actor_id: Optional[str]
    action: str
    object_type: str
    object_id: str
    details: dict
    source: str


def log_event(
    db: Session,
    *,
    org_id: uuid.UUID,
    actor_id: Optional[uuid.UUID],
    action_type: str,
    entity_type: str,
    entity_id: uuid.UUID,
    metadata: Optional[dict] = None,
) -> None:
    """Insert an audit log entry into the current transaction.

    The entry is flushed immediately (not committed) to validate DB constraints
    within the current transaction. The caller's db.commit() persists both the
    business operation and this audit entry atomically.

    Args:
        db:           Active SQLAlchemy session.
        org_id:       Organisation the event belongs to.
        actor_id:     User who triggered the event. None = system action.
        action_type:  Normalised action name (e.g. "DOCUMENT_ARCHIVED").
        entity_type:  Type of the affected entity (e.g. "DOCUMENT").
        entity_id:    Primary key of the affected entity.
        metadata:     Optional dict with action-specific context.

    Raises:
        sqlalchemy.exc.IntegrityError: DB constraint violation.
        Any other SQLAlchemy exception: propagated unchanged.
    """
    entry = AuditLog(
        org_id=org_id,
        actor_id=actor_id,
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata_json=metadata or {},
    )
    db.add(entry)
    db.flush()


async def log_event_async(
    db: AsyncSession,
    *,
    org_id: uuid.UUID,
    actor_id: Optional[uuid.UUID],
    action_type: str,
    entity_type: str,
    entity_id: uuid.UUID,
    metadata: Optional[dict] = None,
) -> None:
    """Insert an audit log entry using async session (Phase 26A).

    This is the async version of log_event(). It works with AsyncSession
    and can be awaited in async route handlers.

    Args:
        db:           Active AsyncSession.
        org_id:       Organisation the event belongs to.
        actor_id:     User who triggered the event. None = system action.
        action_type:  Normalised action name (e.g. "DOCUMENT_ARCHIVED").
        entity_type:  Type of the affected entity (e.g. "DOCUMENT").
        entity_id:    Primary key of the affected entity.
        metadata:     Optional dict with action-specific context.

    Raises:
        sqlalchemy.exc.IntegrityError: DB constraint violation.
        Any other SQLAlchemy exception: propagated unchanged.
    """
    entry = AuditLog(
        org_id=org_id,
        actor_id=actor_id,
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata_json=metadata or {},
    )
    db.add(entry)
    await db.flush()


def get_org_events(
    db: Session,
    org_id: uuid.UUID,
    *,
    page: int = 1,
    page_size: int = 25,
    actor_id: Optional[uuid.UUID] = None,
    event_type: Optional[str] = None,
    object_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> tuple[list[UnifiedEvent], int]:
    """Return unified, paginated events across AuditLog and CallSheetEvent.

    Both tables are filtered by org_id. Results are merged in Python, sorted
    by created_at DESC, and sliced to the requested page.  Two COUNT queries
    and two data queries are issued — O(1) total, no N+1.

    Filters (all optional):
        actor_id    — actor UUID; applied to both tables
        event_type  — action_type (AuditLog) / event_type (CallSheetEvent)
        object_type — entity_type (AuditLog); CallSheetEvent is always
                      CALL_SHEET so non-CALL_SHEET object_type excludes it
        start_date  — created_at >= start_date
        end_date    — created_at <= end_date

    Returns:
        (items, total) where total is the grand total across both tables
        before pagination.
    """
    # ── AuditLog query ──────────────────────────────────────────────────────
    al_q = db.query(AuditLog).filter(AuditLog.org_id == org_id)
    if actor_id is not None:
        al_q = al_q.filter(AuditLog.actor_id == actor_id)
    if event_type is not None:
        al_q = al_q.filter(AuditLog.action_type == event_type)
    if object_type is not None:
        al_q = al_q.filter(AuditLog.entity_type == object_type)
    if start_date is not None:
        al_q = al_q.filter(AuditLog.created_at >= start_date)
    if end_date is not None:
        al_q = al_q.filter(AuditLog.created_at <= end_date)

    # ── CallSheetEvent query ────────────────────────────────────────────────
    # CallSheetEvent rows always belong to object_type CALL_SHEET.
    # Exclude the table entirely when filtering for a different object type.
    include_cse = object_type is None or object_type.upper() == "CALL_SHEET"

    if include_cse:
        cse_q = db.query(CallSheetEvent).filter(CallSheetEvent.org_id == org_id)
        if actor_id is not None:
            cse_q = cse_q.filter(CallSheetEvent.actor_id == actor_id)
        if event_type is not None:
            cse_q = cse_q.filter(CallSheetEvent.event_type == event_type)
        if start_date is not None:
            cse_q = cse_q.filter(CallSheetEvent.created_at >= start_date)
        if end_date is not None:
            cse_q = cse_q.filter(CallSheetEvent.created_at <= end_date)
        cse_total: int = cse_q.count()
        cse_rows = (
            cse_q.order_by(CallSheetEvent.created_at.desc())
            .limit(_FETCH_LIMIT)
            .all()
        )
    else:
        cse_total = 0
        cse_rows = []

    # ── Counts + data ───────────────────────────────────────────────────────
    al_total: int = al_q.count()
    total = al_total + cse_total

    al_rows = (
        al_q.order_by(AuditLog.created_at.desc())
        .limit(_FETCH_LIMIT)
        .all()
    )

    # ── Normalise ───────────────────────────────────────────────────────────
    events: list[UnifiedEvent] = []

    for row in al_rows:
        events.append(UnifiedEvent(
            id=str(row.id),
            created_at=row.created_at,
            actor_id=str(row.actor_id) if row.actor_id else None,
            action=row.action_type,
            object_type=row.entity_type,
            object_id=str(row.entity_id),
            details=row.metadata_json or {},
            source="audit_log",
        ))

    for row in cse_rows:
        events.append(UnifiedEvent(
            id=str(row.id),
            created_at=row.created_at,
            actor_id=str(row.actor_id) if row.actor_id else None,
            action=row.event_type,
            object_type="CALL_SHEET",
            object_id=str(row.call_sheet_id),
            details={},
            source="call_sheet_event",
        ))

    # ── Sort + paginate ─────────────────────────────────────────────────────
    events.sort(key=lambda e: e.created_at, reverse=True)
    offset = (page - 1) * page_size
    return events[offset: offset + page_size], total


async def get_org_events_async(
    db: AsyncSession,
    org_id: uuid.UUID,
    *,
    page: int = 1,
    page_size: int = 25,
    actor_id: Optional[uuid.UUID] = None,
    event_type: Optional[str] = None,
    object_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> tuple[list[UnifiedEvent], int]:
    """Async version of get_org_events() for use with AsyncSession (Phase 26A).

    Returns unified, paginated events across AuditLog and CallSheetEvent.
    """
    # ── AuditLog query ──────────────────────────────────────────────────────
    al_stmt = select(AuditLog).where(AuditLog.org_id == org_id)
    if actor_id is not None:
        al_stmt = al_stmt.where(AuditLog.actor_id == actor_id)
    if event_type is not None:
        al_stmt = al_stmt.where(AuditLog.action_type == event_type)
    if object_type is not None:
        al_stmt = al_stmt.where(AuditLog.entity_type == object_type)
    if start_date is not None:
        al_stmt = al_stmt.where(AuditLog.created_at >= start_date)
    if end_date is not None:
        al_stmt = al_stmt.where(AuditLog.created_at <= end_date)

    # ── CallSheetEvent query ────────────────────────────────────────────────
    include_cse = object_type is None or object_type.upper() == "CALL_SHEET"

    cse_rows = []
    cse_total = 0

    if include_cse:
        cse_stmt = select(CallSheetEvent).where(CallSheetEvent.org_id == org_id)
        if actor_id is not None:
            cse_stmt = cse_stmt.where(CallSheetEvent.actor_id == actor_id)
        if event_type is not None:
            cse_stmt = cse_stmt.where(CallSheetEvent.event_type == event_type)
        if start_date is not None:
            cse_stmt = cse_stmt.where(CallSheetEvent.created_at >= start_date)
        if end_date is not None:
            cse_stmt = cse_stmt.where(CallSheetEvent.created_at <= end_date)

        # Count
        count_stmt = select(AuditLog).where(AuditLog.org_id == org_id)
        for cond in al_stmt._where_criteria[1:]:  # Apply same filters
            count_stmt = count_stmt.where(cond)

        # Execute queries
        result = await db.execute(cse_stmt)
        cse_rows = list(result.scalars().all())
        cse_total = len(cse_rows)

    # ── Execute AuditLog query ──────────────────────────────────────────────
    result = await db.execute(al_stmt)
    al_rows = list(result.scalars().all())
    al_total = len(al_rows)

    total = al_total + cse_total

    # ── Normalise ───────────────────────────────────────────────────────────
    events: list[UnifiedEvent] = []

    for row in al_rows:
        events.append(UnifiedEvent(
            id=str(row.id),
            created_at=row.created_at,
            actor_id=str(row.actor_id) if row.actor_id else None,
            action=row.action_type,
            object_type=row.entity_type,
            object_id=str(row.entity_id),
            details=row.metadata_json or {},
            source="audit_log",
        ))

    for row in cse_rows:
        events.append(UnifiedEvent(
            id=str(row.id),
            created_at=row.created_at,
            actor_id=str(row.actor_id) if row.actor_id else None,
            action=row.event_type,
            object_type="CALL_SHEET",
            object_id=str(row.call_sheet_id),
            details={},
            source="call_sheet_event",
        ))

    # ── Sort + paginate ─────────────────────────────────────────────────────
    events.sort(key=lambda e: e.created_at, reverse=True)
    offset = (page - 1) * page_size
    return events[offset: offset + page_size], total

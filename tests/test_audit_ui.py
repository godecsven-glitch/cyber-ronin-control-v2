"""Tests for Phase 26B — Audit Log UI.

Coverage (15 tests):

Service unit tests (mocked DB — no Postgres required):
  1.  empty result when no events in either table
  2.  AuditLog rows normalised to UnifiedEvent correctly
  3.  CallSheetEvent rows normalised to UnifiedEvent correctly
  4.  total is sum of AuditLog count + CallSheetEvent count
  5.  pagination slices the merged+sorted list correctly
  6.  actor_id filter applied to both table queries
  7.  event_type filter applied to both table queries
  8.  object_type non-CALL_SHEET excludes CallSheetEvent entirely
  9.  object_type CALL_SHEET still includes CallSheetEvent rows
 10.  date range (start_date + end_date) filter applied to both tables

Route tests (TestClient with mocked service + auth):
 11.  GET /orgs/{org_id}/events → 200 with correct envelope
 12.  cross-org request → 403
 13.  unauthenticated request → 401

UI template tests:
 14.  GET /ui/audit → 200
 15.  audit.html contains all expected filter element IDs
"""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from backend.services.audit_service import UnifiedEvent, get_org_events

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_ORG_ID = uuid.uuid4()
_NOW    = datetime.now(timezone.utc)


def _make_al_row(**kw):
    """Minimal AuditLog mock row."""
    row = MagicMock()
    row.id           = kw.get("id",           uuid.uuid4())
    row.org_id       = kw.get("org_id",       _ORG_ID)
    row.actor_id     = kw.get("actor_id",     None)
    row.action_type  = kw.get("action_type",  "ROLE_CHANGED")
    row.entity_type  = kw.get("entity_type",  "ORG_MEMBER")
    row.entity_id    = kw.get("entity_id",    uuid.uuid4())
    row.metadata_json = kw.get("metadata_json", {})
    row.created_at   = kw.get("created_at",   _NOW)
    return row


def _make_cse_row(**kw):
    """Minimal CallSheetEvent mock row."""
    row = MagicMock()
    row.id            = kw.get("id",            uuid.uuid4())
    row.org_id        = kw.get("org_id",        _ORG_ID)
    row.call_sheet_id = kw.get("call_sheet_id", uuid.uuid4())
    row.event_type    = kw.get("event_type",    "locked")
    row.actor_id      = kw.get("actor_id",      None)
    row.created_at    = kw.get("created_at",    _NOW)
    return row


def _make_db(al_rows=None, cse_rows=None, al_count=None, cse_count=None):
    """Return a mocked Session dispatching to per-table query mocks."""
    from database.models import AuditLog, CallSheetEvent

    al_rows  = al_rows  or []
    cse_rows = cse_rows or []
    al_count  = len(al_rows)  if al_count  is None else al_count
    cse_count = len(cse_rows) if cse_count is None else cse_count

    def _make_q(rows, count):
        q = MagicMock()
        q.filter.return_value   = q
        q.order_by.return_value = q
        q.limit.return_value    = q
        q.count.return_value    = count
        q.all.return_value      = rows
        return q

    al_q  = _make_q(al_rows,  al_count)
    cse_q = _make_q(cse_rows, cse_count)

    db = MagicMock()

    def _dispatch(model):
        if model is AuditLog:        return al_q
        if model is CallSheetEvent:  return cse_q
        raise ValueError(f"Unexpected model: {model}")

    db.query.side_effect = _dispatch
    return db


def _make_ctx(org_id):
    from core.auth import UserContext
    return UserContext(
        user_id=uuid.uuid4(),
        email="t@example.com",
        org_id=org_id,
        role="org_admin",
        tier="pro",
    )


# ---------------------------------------------------------------------------
# 1. Empty result when no events
# ---------------------------------------------------------------------------

def test_empty_when_no_events():
    db = _make_db()
    items, total = get_org_events(db, _ORG_ID)
    assert items == []
    assert total == 0


# ---------------------------------------------------------------------------
# 2. AuditLog rows normalised to UnifiedEvent
# ---------------------------------------------------------------------------

def test_audit_log_rows_normalised():
    actor_id  = uuid.uuid4()
    entity_id = uuid.uuid4()
    row = _make_al_row(
        action_type="ALERT_CREATED",
        entity_type="ALERT",
        entity_id=entity_id,
        actor_id=actor_id,
        metadata_json={"score": 42},
    )
    db = _make_db(al_rows=[row])
    items, total = get_org_events(db, _ORG_ID)

    assert total == 1
    assert len(items) == 1
    evt = items[0]
    assert isinstance(evt, UnifiedEvent)
    assert evt.action      == "ALERT_CREATED"
    assert evt.object_type == "ALERT"
    assert evt.object_id   == str(entity_id)
    assert evt.actor_id    == str(actor_id)
    assert evt.details     == {"score": 42}
    assert evt.source      == "audit_log"


# ---------------------------------------------------------------------------
# 3. CallSheetEvent rows normalised to UnifiedEvent
# ---------------------------------------------------------------------------

def test_call_sheet_event_rows_normalised():
    cs_id = uuid.uuid4()
    row   = _make_cse_row(event_type="locked", call_sheet_id=cs_id)
    db    = _make_db(cse_rows=[row])
    items, total = get_org_events(db, _ORG_ID)

    assert total == 1
    assert len(items) == 1
    evt = items[0]
    assert evt.action      == "locked"
    assert evt.object_type == "CALL_SHEET"
    assert evt.object_id   == str(cs_id)
    assert evt.actor_id    is None
    assert evt.details     == {}
    assert evt.source      == "call_sheet_event"


# ---------------------------------------------------------------------------
# 4. Total is sum of both table counts
# ---------------------------------------------------------------------------

def test_total_is_sum_of_both_tables():
    al_rows  = [_make_al_row()  for _ in range(3)]
    cse_rows = [_make_cse_row() for _ in range(4)]
    db       = _make_db(al_rows=al_rows, cse_rows=cse_rows,
                        al_count=3, cse_count=4)
    _, total = get_org_events(db, _ORG_ID)
    assert total == 7


# ---------------------------------------------------------------------------
# 5. Pagination slices merged+sorted list correctly
# ---------------------------------------------------------------------------

def test_pagination_slices_correctly():
    base = datetime.now(timezone.utc)
    # 5 AL rows (most recent) + 5 CSE rows = 10 events total
    al_rows  = [_make_al_row( created_at=base - timedelta(seconds=i))     for i in range(5)]
    cse_rows = [_make_cse_row(created_at=base - timedelta(seconds=5 + i)) for i in range(5)]
    db = _make_db(al_rows=al_rows, cse_rows=cse_rows, al_count=5, cse_count=5)

    page1, total = get_org_events(db, _ORG_ID, page=1, page_size=3)
    assert total == 10
    assert len(page1) == 3

    page2, _ = get_org_events(db, _ORG_ID, page=2, page_size=3)
    assert len(page2) == 3

    # Page 1 items are more recent than page 2 items
    assert page1[0].created_at >= page2[0].created_at


# ---------------------------------------------------------------------------
# 6. Actor filter applied to both table queries
# ---------------------------------------------------------------------------

def test_actor_id_filter_applies_to_both_tables():
    from database.models import AuditLog, CallSheetEvent
    actor_id = uuid.uuid4()
    db = _make_db()
    get_org_events(db, _ORG_ID, actor_id=actor_id)

    al_q  = db.query.side_effect(AuditLog)
    cse_q = db.query.side_effect(CallSheetEvent)
    # Each query receives at least: org filter + actor filter → ≥ 2 filter calls
    assert al_q.filter.call_count  >= 2
    assert cse_q.filter.call_count >= 2


# ---------------------------------------------------------------------------
# 7. Event type filter applied to both table queries
# ---------------------------------------------------------------------------

def test_event_type_filter_applies_to_both_tables():
    from database.models import AuditLog, CallSheetEvent
    db = _make_db()
    get_org_events(db, _ORG_ID, event_type="locked")

    al_q  = db.query.side_effect(AuditLog)
    cse_q = db.query.side_effect(CallSheetEvent)
    assert al_q.filter.call_count  >= 2
    assert cse_q.filter.call_count >= 2


# ---------------------------------------------------------------------------
# 8. object_type non-CALL_SHEET excludes CallSheetEvent entirely
# ---------------------------------------------------------------------------

def test_object_type_non_call_sheet_excludes_cse():
    cse_rows = [_make_cse_row() for _ in range(3)]
    # al_count=0 so AuditLog contributes nothing; CSE would contribute 3 but
    # should be excluded because object_type="ALERT" ≠ CALL_SHEET
    db = _make_db(al_rows=[], cse_rows=cse_rows, al_count=0, cse_count=3)

    items, total = get_org_events(db, _ORG_ID, object_type="ALERT")

    # CSE is skipped entirely; total = al_count (0)
    assert total == 0
    assert items == []


# ---------------------------------------------------------------------------
# 9. object_type CALL_SHEET still includes CallSheetEvent rows
# ---------------------------------------------------------------------------

def test_object_type_call_sheet_includes_cse():
    cse_rows = [_make_cse_row() for _ in range(2)]
    db = _make_db(al_rows=[], cse_rows=cse_rows, al_count=0, cse_count=2)

    items, total = get_org_events(db, _ORG_ID, object_type="CALL_SHEET")

    assert total == 2
    assert len(items) == 2
    assert all(e.object_type == "CALL_SHEET" for e in items)


# ---------------------------------------------------------------------------
# 10. Date range filter applied to both tables
# ---------------------------------------------------------------------------

def test_date_range_filter_applied():
    from database.models import AuditLog
    db    = _make_db()
    start = _NOW - timedelta(days=7)
    end   = _NOW
    get_org_events(db, _ORG_ID, start_date=start, end_date=end)

    al_q = db.query.side_effect(AuditLog)
    # org filter + start_date filter + end_date filter → ≥ 3 calls
    assert al_q.filter.call_count >= 3


# ---------------------------------------------------------------------------
# Route tests — TestClient with mocked service + auth
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 11. GET /orgs/{org_id}/events → 200
# ---------------------------------------------------------------------------

def test_list_org_events_route_200():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id = uuid.uuid4()
    ctx    = _make_ctx(org_id)
    db     = _make_db()

    with patch("backend.services.audit_service.get_org_events") as mock_fn:
        mock_fn.return_value = ([], 0)
        app.dependency_overrides[get_current_user] = lambda: ctx
        app.dependency_overrides[get_db]           = lambda: db
        try:
            resp = TestClient(app).get(f"/orgs/{org_id}/events")
        finally:
            app.dependency_overrides.pop(get_current_user, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 200
    data = resp.json()
    assert "items"     in data
    assert "total"     in data
    assert "page"      in data
    assert "page_size" in data
    assert data["total"] == 0
    assert data["page"]  == 1


# ---------------------------------------------------------------------------
# 12. Cross-org request → 403
# ---------------------------------------------------------------------------

def test_list_org_events_cross_org_403():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id       = uuid.uuid4()
    other_org_id = uuid.uuid4()
    ctx          = _make_ctx(other_org_id)
    db           = _make_db()

    app.dependency_overrides[get_current_user] = lambda: ctx
    app.dependency_overrides[get_db]           = lambda: db
    try:
        resp = TestClient(app).get(f"/orgs/{org_id}/events")
    finally:
        app.dependency_overrides.pop(get_current_user, None)
        app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# 13. Unauthenticated → 401
# ---------------------------------------------------------------------------

def test_list_org_events_no_auth_401():
    from fastapi.testclient import TestClient
    from api.main import app

    resp = TestClient(app, raise_server_exceptions=False).get(
        f"/orgs/{uuid.uuid4()}/events"
    )
    assert resp.status_code == 401


# ---------------------------------------------------------------------------
# UI template tests
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 14. GET /ui/audit → 200
# ---------------------------------------------------------------------------

def test_audit_ui_page_200():
    from fastapi.testclient import TestClient
    from api.main import app

    resp = TestClient(app, raise_server_exceptions=False).get("/ui/audit")
    assert resp.status_code == 200


# ---------------------------------------------------------------------------
# 15. audit.html contains all expected filter element IDs
# ---------------------------------------------------------------------------

def test_audit_html_contains_filter_elements():
    from fastapi.testclient import TestClient
    from api.main import app

    resp = TestClient(app, raise_server_exceptions=False).get("/ui/audit")
    assert resp.status_code == 200
    body = resp.text
    assert "filter-event-type"  in body
    assert "filter-object-type" in body
    assert "filter-start-date"  in body
    assert "filter-end-date"    in body
    assert "loadEvents"         in body
    assert "changePage"         in body

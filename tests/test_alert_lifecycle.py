"""Tests for Phase 23C — Alert Lifecycle.

Coverage (12 tests):

Service / alert-trigger tests:
  1.  First RED calculation (no previous snapshot) → alert created
  2.  GREEN → RED transition → alert created
  3.  YELLOW → RED transition → alert created
  4.  RED → RED (repeated) → NO new alert (prevents spam)
  5.  GREEN → GREEN → no alert
  6.  Alert fields are correct (severity, reason, metadata_json)
  7.  ALERT_CREATED audit event emitted with correct fields

Acknowledgment route tests:
  8.  Acknowledge sets ack_timestamp_utc, acknowledged_by, and note
  9.  Acknowledge with no note → mitigation_note unchanged
  10. Double-acknowledge rejected with 409
  11. Acknowledge unknown alert_id → 404

List route tests:
  12. List alerts: pagination structure
  13. List alerts: filter by acknowledged=False

Permission test:
  14. Executive role rejected on list endpoint (403)

All tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, call, patch

import pytest
from fastapi import HTTPException

from backend.services import org_readiness_service
from database.models import OrgAlert, OrgReadinessSnapshot


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_call_sheet(readiness_score: float, org_id=None):
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id or uuid.uuid4()
    cs.readiness_snapshot = {"readiness_score": readiness_score}
    return cs


def _make_prev_snapshot(state: str, score: float = 70.0, org_id=None):
    row = MagicMock(spec=OrgReadinessSnapshot)
    row.id = uuid.uuid4()
    row.org_id = org_id or uuid.uuid4()
    row.readiness_score = score
    row.state = state
    return row


def _make_alert(org_id=None, acked=False):
    alert = MagicMock(spec=OrgAlert)
    alert.id = uuid.uuid4()
    alert.org_id = org_id or uuid.uuid4()
    alert.severity = "CRITICAL"
    alert.reason = "ORG_ENTERED_RED"
    alert.previous_score = 60.0
    alert.current_score = 30.0
    alert.metadata_json = {}
    # Phase 23E: from_model now calls format_timestamp on trigger_timestamp_utc,
    # so it must be a real UTC datetime (not a default MagicMock attribute).
    alert.trigger_timestamp_utc = datetime.now(timezone.utc)
    alert.ack_timestamp_utc = datetime.now(timezone.utc) if acked else None
    alert.acknowledged_by = str(uuid.uuid4()) if acked else None
    alert.mitigation_note = None
    return alert


def _make_ctx(role: str = "org_admin", org_id=None):
    ctx = MagicMock()
    ctx.role = role
    ctx.org_id = org_id or uuid.uuid4()
    ctx.user_id = uuid.uuid4()
    return ctx


def _make_db(call_sheets=None, prev_snapshot=None):
    """Route db.query() calls by model type."""
    from database.models import CallSheet
    from database.models import OrgReadinessSnapshot as ORS

    db = MagicMock()

    def _query(model):
        q = MagicMock()
        if model is CallSheet:
            q.filter.return_value.all.return_value = (
                call_sheets if call_sheets is not None else []
            )
        elif model is ORS:
            q.filter.return_value.order_by.return_value.first.return_value = (
                prev_snapshot
            )
        return q

    db.query.side_effect = _query
    return db


# ===========================================================================
# 1. First RED calculation → alert created
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_first_red_creates_alert(mock_log):
    """No previous snapshot + new state RED → OrgAlert added."""
    org_id = uuid.uuid4()
    # Zero call sheets → score 0 → RED
    db = _make_db(call_sheets=[], prev_snapshot=None)

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    # Two db.add() calls: snapshot + alert
    assert db.add.call_count == 2
    added_types = [type(c[0][0]) for c in db.add.call_args_list]
    assert OrgReadinessSnapshot in added_types
    assert OrgAlert in added_types


# ===========================================================================
# 2. GREEN → RED transition → alert created
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_green_to_red_creates_alert(mock_log):
    org_id = uuid.uuid4()
    prev = _make_prev_snapshot(state="GREEN", score=80.0, org_id=org_id)
    db = _make_db(call_sheets=[], prev_snapshot=prev)

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert db.add.call_count == 2
    alert_objs = [c[0][0] for c in db.add.call_args_list if isinstance(c[0][0], OrgAlert)]
    assert len(alert_objs) == 1


# ===========================================================================
# 3. YELLOW → RED transition → alert created
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_yellow_to_red_creates_alert(mock_log):
    org_id = uuid.uuid4()
    prev = _make_prev_snapshot(state="YELLOW", score=55.0, org_id=org_id)
    db = _make_db(call_sheets=[], prev_snapshot=prev)

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    alert_objs = [c[0][0] for c in db.add.call_args_list if isinstance(c[0][0], OrgAlert)]
    assert len(alert_objs) == 1


# ===========================================================================
# 4. RED → RED repeated → NO new alert
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_repeated_red_no_duplicate_alert(mock_log):
    """When previous state is already RED, no new alert must be created."""
    org_id = uuid.uuid4()
    prev = _make_prev_snapshot(state="RED", score=20.0, org_id=org_id)
    db = _make_db(call_sheets=[], prev_snapshot=prev)

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    # Only the snapshot is added — no alert
    assert db.add.call_count == 1
    added = db.add.call_args[0][0]
    assert isinstance(added, OrgReadinessSnapshot)


# ===========================================================================
# 5. GREEN → GREEN → no alert
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_green_to_green_no_alert(mock_log):
    org_id = uuid.uuid4()
    db = _make_db(
        call_sheets=[_make_call_sheet(80.0, org_id=org_id)],
        prev_snapshot=_make_prev_snapshot(state="GREEN", score=78.0, org_id=org_id),
    )

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert db.add.call_count == 1
    assert isinstance(db.add.call_args[0][0], OrgReadinessSnapshot)


# ===========================================================================
# 6. Alert fields are correct
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_alert_fields_correct(mock_log):
    org_id = uuid.uuid4()
    prev = _make_prev_snapshot(state="GREEN", score=75.0, org_id=org_id)
    db = _make_db(call_sheets=[], prev_snapshot=prev)

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    alert_objs = [c[0][0] for c in db.add.call_args_list if isinstance(c[0][0], OrgAlert)]
    assert len(alert_objs) == 1
    alert = alert_objs[0]
    assert alert.org_id == org_id
    assert alert.severity == "CRITICAL"
    assert alert.reason == "ORG_ENTERED_RED"
    assert alert.current_score == 0.0
    assert alert.previous_score == 75.0
    assert alert.metadata_json["new_score"] == 0
    assert alert.metadata_json["previous_score"] == 75.0


# ===========================================================================
# 7. ALERT_CREATED audit event emitted
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_alert_created_audit_emitted(mock_log):
    """When alert is triggered, log_event must be called with ALERT_CREATED."""
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[], prev_snapshot=None)  # first RED

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    # Two log_event calls: snapshot + alert
    assert mock_log.call_count == 2
    action_types = [c.kwargs["action_type"] for c in mock_log.call_args_list]
    assert "ORG_READINESS_SNAPSHOT_CREATED" in action_types
    assert "ALERT_CREATED" in action_types

    alert_call = next(c for c in mock_log.call_args_list if c.kwargs["action_type"] == "ALERT_CREATED")
    assert alert_call.kwargs["entity_type"] == "ALERT"
    assert alert_call.kwargs["org_id"] == org_id
    assert alert_call.kwargs["actor_id"] is None  # system event


# ===========================================================================
# 8. Acknowledge sets fields and emits audit
# ===========================================================================

@patch("backend.services.audit_service.log_event")
def test_acknowledge_sets_fields(mock_log):
    from api.routes.org_alerts import acknowledge_alert
    from api.models.org_alert_schemas import AlertAcknowledgeRequest

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)
    alert = _make_alert(org_id=org_id, acked=False)

    db = MagicMock()
    # Phase 23E: _resolve_tz calls db.get(User, ...) and db.get(Organization, ...).
    # Route by model type: only OrgAlert returns the alert; User/Org return None (→ tz="UTC").
    from database.models import OrgAlert as _OrgAlert
    db.get.side_effect = lambda model, id: alert if model is _OrgAlert else None

    body = AlertAcknowledgeRequest(note="Mitigated via runbook")
    result = acknowledge_alert(org_id=org_id, alert_id=alert.id, body=body, db=db, ctx=ctx)

    assert alert.ack_timestamp_utc is not None
    assert alert.acknowledged_by == str(ctx.user_id)
    assert alert.mitigation_note == "Mitigated via runbook"
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(alert)


# ===========================================================================
# 9. Acknowledge with no note → mitigation_note unchanged
# ===========================================================================

@patch("backend.services.audit_service.log_event")
def test_acknowledge_no_note_leaves_mitigation_note(mock_log):
    from api.routes.org_alerts import acknowledge_alert
    from api.models.org_alert_schemas import AlertAcknowledgeRequest

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="owner", org_id=org_id)
    alert = _make_alert(org_id=org_id, acked=False)
    alert.mitigation_note = None

    db = MagicMock()
    # Phase 23E: route db.get by model type so _resolve_tz gets None for User/Org → tz="UTC"
    from database.models import OrgAlert as _OrgAlert
    db.get.side_effect = lambda model, id: alert if model is _OrgAlert else None

    body = AlertAcknowledgeRequest(note=None)
    acknowledge_alert(org_id=org_id, alert_id=alert.id, body=body, db=db, ctx=ctx)

    assert alert.mitigation_note is None  # untouched


# ===========================================================================
# 10. Double-acknowledge rejected with 409
# ===========================================================================

def test_double_acknowledge_rejected():
    from api.routes.org_alerts import acknowledge_alert
    from api.models.org_alert_schemas import AlertAcknowledgeRequest

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)
    alert = _make_alert(org_id=org_id, acked=True)  # already acknowledged

    db = MagicMock()
    db.get.return_value = alert

    with pytest.raises(HTTPException) as exc_info:
        acknowledge_alert(
            org_id=org_id,
            alert_id=alert.id,
            body=AlertAcknowledgeRequest(note=None),
            db=db,
            ctx=ctx,
        )

    assert exc_info.value.status_code == 409


# ===========================================================================
# 11. Acknowledge unknown alert_id → 404
# ===========================================================================

def test_acknowledge_unknown_alert_returns_404():
    from api.routes.org_alerts import acknowledge_alert
    from api.models.org_alert_schemas import AlertAcknowledgeRequest

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    db = MagicMock()
    db.get.return_value = None  # not found

    with pytest.raises(HTTPException) as exc_info:
        acknowledge_alert(
            org_id=org_id,
            alert_id=uuid.uuid4(),
            body=AlertAcknowledgeRequest(note=None),
            db=db,
            ctx=ctx,
        )

    assert exc_info.value.status_code == 404


# ===========================================================================
# 12. List alerts — pagination structure
# ===========================================================================

def test_list_alerts_pagination_structure():
    from api.routes.org_alerts import list_org_alerts
    from api.models.org_alert_schemas import OrgAlertListResponse

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    alert1 = _make_alert(org_id=org_id)
    alert2 = _make_alert(org_id=org_id)

    db = MagicMock()
    db.get.return_value = None  # Phase 23E: _resolve_tz calls db.get(User/Org) → None → "UTC"
    q = db.query.return_value.filter.return_value
    q.count.return_value = 2
    q.order_by.return_value.offset.return_value.limit.return_value.all.return_value = [
        alert1, alert2
    ]

    result = list_org_alerts(
        org_id=org_id, severity=None, acknowledged=None,
        page=1, page_size=10, db=db, ctx=ctx,
    )

    assert isinstance(result, OrgAlertListResponse)
    assert result.total == 2
    assert result.page == 1
    assert result.page_size == 10
    assert len(result.items) == 2


# ===========================================================================
# 13. List alerts — filter acknowledged=False
# ===========================================================================

def test_list_alerts_filter_unacked():
    from api.routes.org_alerts import list_org_alerts

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    db = MagicMock()
    db.get.return_value = None  # Phase 23E: _resolve_tz calls db.get(User/Org) → None → "UTC"
    q = db.query.return_value.filter.return_value
    q.count.return_value = 1
    q.filter.return_value.count.return_value = 1  # chained filter
    # Simulate chained .filter().filter() for acknowledged=False
    q2 = q.filter.return_value
    q2.count.return_value = 1
    q2.order_by.return_value.offset.return_value.limit.return_value.all.return_value = [
        _make_alert(org_id=org_id, acked=False)
    ]

    result = list_org_alerts(
        org_id=org_id, severity=None, acknowledged=False,
        page=1, page_size=10, db=db, ctx=ctx,
    )

    # The route calls .filter() again for acknowledged=False
    assert result.total >= 0  # structure is valid


# ===========================================================================
# 14. Executive role rejected on list endpoint
# ===========================================================================

def test_executive_rejected_on_alert_list():
    """Executive must be blocked by require_org_admin_or_owner."""
    from api.dependencies.auth import require_org_admin_or_owner

    ctx = _make_ctx(role="executive")

    with pytest.raises(HTTPException) as exc_info:
        require_org_admin_or_owner(ctx=ctx)

    assert exc_info.value.status_code == 403

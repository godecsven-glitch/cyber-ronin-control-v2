"""Tests for Phase 23B — Org Readiness Index.

Coverage (12 tests):

Service tests:
  1.  No projects → score 0, state RED
  2.  Single GREEN project → score matches, state GREEN
  3.  RED multiplier (×0.9) applied when any project is RED
  4.  YELLOW multiplier (×0.95) applied when >30% projects are YELLOW
  5.  Both multipliers stack when both conditions met
  6.  Snapshot inserted into db (OrgReadinessSnapshot row added)
  7.  Audit event emitted with correct action_type and metadata

Route tests:
  8.  POST calculate returns 200 + snapshot response
  9.  GET latest returns 404 when no snapshots exist
  10. GET history pagination returns correct structure
  11. GET trend returns correct delta between two snapshots
  12. Permission rejected (403) for executive role

All tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from backend.services import org_readiness_service
from core.constants import ORG_READINESS_CALCULATION_VERSION
from database.models import OrgReadinessSnapshot


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_call_sheet(readiness_score: float, org_id=None):
    """Build a mock CallSheet with a readiness_snapshot dict."""
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id or uuid.uuid4()
    cs.readiness_snapshot = {"readiness_score": readiness_score}
    return cs


def _make_snapshot(score: float, state: str, org_id=None, ts=None):
    """Build a mock OrgReadinessSnapshot row."""
    row = MagicMock(spec=OrgReadinessSnapshot)
    row.id = uuid.uuid4()
    row.org_id = org_id or uuid.uuid4()
    row.readiness_score = score
    row.state = state
    row.project_count = 1
    row.breakdown_json = {"final_score": round(score)}
    row.calculation_version = ORG_READINESS_CALCULATION_VERSION
    row.timestamp_utc = ts or datetime.now(timezone.utc)
    return row


def _make_ctx(role: str = "org_admin", org_id=None):
    ctx = MagicMock()
    ctx.role = role
    ctx.org_id = org_id or uuid.uuid4()
    ctx.user_id = uuid.uuid4()
    return ctx


def _make_db(call_sheets=None, prev_snapshot=None):
    """Build a mock DB session that routes query() calls by model type.

    CallSheet queries  → returns call_sheets list via .filter().all()
    OrgReadinessSnapshot queries → returns prev_snapshot via .filter().order_by().first()
    """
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
# 1. No projects → score 0, state RED
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_no_projects_returns_score_zero_red(mock_log):
    db = _make_db(call_sheets=[])
    org_id = uuid.uuid4()

    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert snapshot.readiness_score == 0.0
    assert snapshot.state == "RED"
    assert snapshot.project_count == 0
    assert snapshot.breakdown_json["project_scores"] == []


# ===========================================================================
# 2. Single GREEN project → score matches
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_single_green_project_score_matches(mock_log):
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[_make_call_sheet(80.0, org_id=org_id)])

    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert snapshot.readiness_score == 80.0
    assert snapshot.state == "GREEN"
    assert snapshot.project_count == 1


# ===========================================================================
# 3. RED multiplier applied when any project is RED (score < 50)
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_red_multiplier_applied(mock_log):
    # scores: 80 (GREEN) + 10 (RED) → base=45, ×0.9=40.5 → round=40 (RED)
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[
        _make_call_sheet(80.0, org_id=org_id),
        _make_call_sheet(10.0, org_id=org_id),
    ])

    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert snapshot.readiness_score == 40.0  # round(45 * 0.9) = round(40.5) = 40 (banker's rounding)
    # Verify red_penalty was applied
    assert snapshot.breakdown_json["multipliers_applied"]["red_penalty"] is True
    assert snapshot.breakdown_json["multipliers_applied"]["yellow_penalty"] is False


@patch("backend.services.org_readiness_service.log_event")
def test_red_multiplier_reduces_score(mock_log):
    """Stricter version: verifies the multiplier actually lowers the score."""
    org_id = uuid.uuid4()
    # base=45 → with 0.9 → 40.5 (rounds to 40 in Python's banker rounding, or 41)
    db = _make_db(call_sheets=[
        _make_call_sheet(80.0, org_id=org_id),
        _make_call_sheet(10.0, org_id=org_id),
    ])
    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)
    # Without penalty it would be round(45)=45; with 0.9 it must be < 45
    assert snapshot.readiness_score < 45


# ===========================================================================
# 4. YELLOW multiplier applied when >30% projects are YELLOW
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_yellow_multiplier_applied(mock_log):
    # 4 projects: 1 GREEN (80), 3 YELLOW (60,60,60) → 75% YELLOW > 30%
    # base = (80+60+60+60)/4 = 65.0, ×0.95 = 61.75 → 62
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[
        _make_call_sheet(80.0, org_id=org_id),
        _make_call_sheet(60.0, org_id=org_id),
        _make_call_sheet(60.0, org_id=org_id),
        _make_call_sheet(60.0, org_id=org_id),
    ])

    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    assert snapshot.breakdown_json["multipliers_applied"]["yellow_penalty"] is True
    assert snapshot.breakdown_json["multipliers_applied"]["red_penalty"] is False
    # base=65 → ×0.95=61.75 → 62
    assert snapshot.readiness_score == round(65.0 * 0.95)


# ===========================================================================
# 5. Both multipliers stack
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_both_multipliers_stack(mock_log):
    # 4 projects: 1 GREEN (80), 1 RED (20), 2 YELLOW (60,60)
    # base = (80+20+60+60)/4 = 55.0
    # red_penalty=True, yellow_penalty=True (2/4=50% > 30%)
    # 55 × 0.9 × 0.95 = 55 × 0.855 = 47.025 → 47 (RED)
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[
        _make_call_sheet(80.0, org_id=org_id),
        _make_call_sheet(20.0, org_id=org_id),
        _make_call_sheet(60.0, org_id=org_id),
        _make_call_sheet(60.0, org_id=org_id),
    ])

    snapshot = org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    multipliers = snapshot.breakdown_json["multipliers_applied"]
    assert multipliers["red_penalty"] is True
    assert multipliers["yellow_penalty"] is True
    assert snapshot.readiness_score == round(55.0 * 0.9 * 0.95)


# ===========================================================================
# 6. Snapshot inserted into db
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_snapshot_inserted_into_db(mock_log):
    # Use a GREEN project so no alert is triggered (only snapshot is added).
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[_make_call_sheet(80.0, org_id=org_id)])

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    # Exactly one db.add() call: the snapshot row
    db.add.assert_called_once()
    added = db.add.call_args[0][0]
    assert isinstance(added, OrgReadinessSnapshot)
    assert added.org_id == org_id
    assert added.calculation_version == ORG_READINESS_CALCULATION_VERSION
    db.commit.assert_called_once()


# ===========================================================================
# 7. Audit event emitted with correct fields
# ===========================================================================

@patch("backend.services.org_readiness_service.log_event")
def test_audit_event_emitted(mock_log):
    org_id = uuid.uuid4()
    db = _make_db(call_sheets=[_make_call_sheet(80.0, org_id=org_id)])

    org_readiness_service.calculate_org_readiness(db, org_id=org_id)

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "ORG_READINESS_SNAPSHOT_CREATED"
    assert kwargs["entity_type"] == "ORGANIZATION"
    assert kwargs["org_id"] == org_id
    assert "score" in kwargs["metadata"]
    assert "state" in kwargs["metadata"]
    assert "project_count" in kwargs["metadata"]


# ===========================================================================
# 8. POST /calculate returns 200 + snapshot response
# ===========================================================================

@patch("api.routes.org_readiness.calculate_org_readiness")
def test_calculate_endpoint_returns_snapshot(mock_calc):
    from api.routes.org_readiness import calculate_readiness
    from api.models.org_readiness_schemas import OrgReadinessSnapshotResponse

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    mock_snapshot = _make_snapshot(score=78.0, state="GREEN", org_id=org_id)
    mock_calc.return_value = mock_snapshot

    db = MagicMock()
    db.get.return_value = None  # Phase 23E: _resolve_tz calls db.get(User/Org) → None → "UTC"
    result = calculate_readiness(org_id=org_id, db=db, ctx=ctx)

    mock_calc.assert_called_once_with(db, org_id=org_id, actor_id=ctx.user_id)
    assert isinstance(result, OrgReadinessSnapshotResponse)
    assert result.score == 78
    assert result.state == "GREEN"


# ===========================================================================
# 9. GET /latest returns 404 when no snapshots exist
# ===========================================================================

def test_latest_returns_404_when_no_snapshots():
    from api.routes.org_readiness import get_readiness_latest

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="owner", org_id=org_id)

    db = MagicMock()
    (
        db.query.return_value
        .filter.return_value
        .order_by.return_value
        .first.return_value
    ) = None

    with pytest.raises(HTTPException) as exc_info:
        get_readiness_latest(org_id=org_id, db=db, ctx=ctx)

    assert exc_info.value.status_code == 404


# ===========================================================================
# 10. GET /history pagination returns correct structure
# ===========================================================================

def test_history_pagination_structure():
    from api.routes.org_readiness import get_readiness_history
    from api.models.org_readiness_schemas import OrgReadinessHistoryResponse

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    snap1 = _make_snapshot(score=80.0, state="GREEN", org_id=org_id)
    snap2 = _make_snapshot(score=65.0, state="YELLOW", org_id=org_id)

    db = MagicMock()
    db.get.return_value = None  # Phase 23E: _resolve_tz calls db.get(User/Org) → None → "UTC"
    q = db.query.return_value.filter.return_value
    q.count.return_value = 2
    q.order_by.return_value.offset.return_value.limit.return_value.all.return_value = [snap1, snap2]

    result = get_readiness_history(org_id=org_id, page=1, page_size=10, db=db, ctx=ctx)

    assert isinstance(result, OrgReadinessHistoryResponse)
    assert result.total == 2
    assert result.page == 1
    assert result.page_size == 10
    assert len(result.items) == 2


# ===========================================================================
# 11. GET /trend returns correct delta
# ===========================================================================

def test_trend_returns_correct_delta():
    from api.routes.org_readiness import get_readiness_trend
    from api.models.org_readiness_schemas import OrgReadinessTrendResponse

    org_id = uuid.uuid4()
    ctx = _make_ctx(role="org_admin", org_id=org_id)

    current = _make_snapshot(score=80.0, state="GREEN", org_id=org_id)
    previous = _make_snapshot(score=65.0, state="YELLOW", org_id=org_id)

    db = MagicMock()
    (
        db.query.return_value
        .filter.return_value
        .order_by.return_value
        .limit.return_value
        .all.return_value
    ) = [current, previous]

    result = get_readiness_trend(org_id=org_id, db=db, ctx=ctx)

    assert isinstance(result, OrgReadinessTrendResponse)
    assert result.current_score == 80
    assert result.previous_score == 65
    assert result.delta == 15  # 80 - 65
    assert result.state == "GREEN"
    assert result.previous_state == "YELLOW"


# ===========================================================================
# 12. Permission rejected for executive role
# ===========================================================================

def test_executive_role_rejected():
    """executive is above org_admin in rank but must be explicitly rejected."""
    from api.dependencies.auth import require_org_admin_or_owner

    ctx = _make_ctx(role="executive")

    with pytest.raises(HTTPException) as exc_info:
        require_org_admin_or_owner(ctx=ctx)

    assert exc_info.value.status_code == 403


def test_member_role_rejected():
    """member role must also be rejected."""
    from api.dependencies.auth import require_org_admin_or_owner

    ctx = _make_ctx(role="member")

    with pytest.raises(HTTPException) as exc_info:
        require_org_admin_or_owner(ctx=ctx)

    assert exc_info.value.status_code == 403


def test_owner_role_allowed():
    """owner must pass the permission check without raising."""
    from api.dependencies.auth import require_org_admin_or_owner

    ctx = _make_ctx(role="owner")
    result = require_org_admin_or_owner(ctx=ctx)
    assert result is ctx

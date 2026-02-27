"""Tests for IntegrityMonitor — 5 drift detection tests.

Mocks ReadinessEngine and db.Session — no Postgres required.
Verifies: threshold logic, severity assignment, no-event paths,
positive/negative delta handling, baseline initialization.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from backend.services.integrity_monitor import IntegrityMonitor
from backend.services.readiness_engine import ReadinessResult
from core.constants import DRIFT_CRITICAL_THRESHOLD, DRIFT_WARNING_THRESHOLD
from database.models import IntegrityEvent


def _make_result(score: float) -> ReadinessResult:
    """Build a ReadinessResult with a specific score."""
    return ReadinessResult(
        readiness_score=score,
        is_ready=score >= 70,
        sub_scores={d: score for d in ["crew", "contract", "location", "equipment", "budget", "risk"]},
        computed_at=datetime.now(timezone.utc),
    )


def _make_call_sheet(previous_score: float | None, production_id: str = "prod-001") -> MagicMock:
    """Build a mock CallSheet with a controlled previous readiness_snapshot."""
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.production_id = production_id
    cs.readiness_snapshot = (
        {"readiness_score": previous_score} if previous_score is not None else None
    )
    return cs


def _make_monitor(new_score: float) -> tuple[IntegrityMonitor, MagicMock]:
    """Build an IntegrityMonitor with a mock ReadinessEngine returning new_score."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(new_score)
    monitor = IntegrityMonitor(readiness_engine=mock_engine)
    return monitor, mock_engine


def _make_db(call_sheet: MagicMock) -> MagicMock:
    """Build a mock db session returning the given call_sheet."""
    db = MagicMock()
    db.get.return_value = call_sheet
    return db


# ===========================================================================
# TEST CASES
# ===========================================================================


def test_small_delta_produces_no_event():
    """abs(delta) < DRIFT_WARNING_THRESHOLD → returns None, no event persisted."""
    cs = _make_call_sheet(previous_score=80.0)
    monitor, _ = _make_monitor(new_score=83.0)  # delta = +3 (below 5)
    db = _make_db(cs)

    result = monitor.handle_domain_change(db, cs.id, "crew")

    assert result is None
    # db.add should not have been called with an IntegrityEvent
    for call_args in db.add.call_args_list:
        assert not isinstance(call_args[0][0], IntegrityEvent)


def test_warning_delta_creates_warning_event():
    """abs(delta) >= DRIFT_WARNING_THRESHOLD but < CRITICAL → severity 'warning'."""
    cs = _make_call_sheet(previous_score=80.0)
    monitor, _ = _make_monitor(new_score=74.0)  # delta = -6 (>= 5)
    db = _make_db(cs)

    event = monitor.handle_domain_change(db, cs.id, "equipment")

    assert event is not None
    assert isinstance(event, IntegrityEvent)
    assert event.severity == "warning"
    assert event.previous_score == 80.0
    assert event.new_score == 74.0
    assert abs(event.delta) >= DRIFT_WARNING_THRESHOLD
    assert event.triggered_domain == "equipment"


def test_critical_delta_creates_critical_event():
    """abs(delta) >= DRIFT_CRITICAL_THRESHOLD → severity 'critical'."""
    cs = _make_call_sheet(previous_score=85.0)
    monitor, _ = _make_monitor(new_score=65.0)  # delta = -20 (>= 15)
    db = _make_db(cs)

    event = monitor.handle_domain_change(db, cs.id, "risk")

    assert event is not None
    assert event.severity == "critical"
    assert event.previous_score == 85.0
    assert event.new_score == 65.0
    assert abs(event.delta) >= DRIFT_CRITICAL_THRESHOLD
    assert event.triggered_domain == "risk"


def test_positive_critical_delta_handled():
    """Score INCREASES by >= 15 → also critical (both directions are tracked)."""
    cs = _make_call_sheet(previous_score=60.0)
    monitor, _ = _make_monitor(new_score=80.0)  # delta = +20 (abs = 20 >= 15)
    db = _make_db(cs)

    event = monitor.handle_domain_change(db, cs.id, "location")

    assert event is not None
    assert event.severity == "critical"
    assert event.delta == pytest.approx(20.0)
    assert abs(event.delta) >= DRIFT_CRITICAL_THRESHOLD


def test_no_previous_snapshot_stores_baseline_no_event():
    """When readiness_snapshot is None (first mutation), store score but no event."""
    cs = _make_call_sheet(previous_score=None)  # no baseline
    monitor, _ = _make_monitor(new_score=75.0)
    db = _make_db(cs)

    result = monitor.handle_domain_change(db, cs.id, "budget")

    assert result is None
    # The new score should be stored in the call sheet's snapshot
    assert cs.readiness_snapshot is not None
    assert cs.readiness_snapshot["readiness_score"] == 75.0
    # db.commit must still be called (to persist the baseline)
    db.commit.assert_called()

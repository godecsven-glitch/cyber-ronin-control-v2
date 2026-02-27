"""Tests for CallSheetService flow — 7 service-layer behavior tests.

Mocks DB session and ReadinessEngine — no Postgres required.
Tests: publish gate, version tracking, snapshot integrity, immutability.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, call

import pytest

from backend.services.call_sheet_service import CallSheetService
from backend.services.readiness_engine import ReadinessResult
from core.constants import READINESS_THRESHOLD
from core.exceptions import ReadinessThresholdError


def _make_result(score: float) -> ReadinessResult:
    """Build a ReadinessResult with a specific score."""
    return ReadinessResult(
        readiness_score=score,
        is_ready=score >= READINESS_THRESHOLD,
        sub_scores={
            "crew": score,
            "contract": score,
            "location": score,
            "equipment": score,
            "budget": score,
            "risk": score,
        },
        computed_at=datetime.now(timezone.utc),
    )


def _make_call_sheet(version: int = 1) -> MagicMock:
    """Build a mock CallSheet with integer version (so += 1 works)."""
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.version = version
    cs.html_content = None
    cs.readiness_snapshot = None
    cs.published = False
    return cs


def _make_service(mock_engine: MagicMock) -> tuple[CallSheetService, MagicMock]:
    """Build a CallSheetService with injected mock engine and db."""
    service = CallSheetService(readiness_engine=mock_engine)
    mock_db = MagicMock()
    return service, mock_db


# ===========================================================================
# TEST CASES
# ===========================================================================


def test_publish_succeeds_when_readiness_meets_threshold():
    """publish() returns a snapshot when readiness_score >= 70."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(85.0)

    call_sheet = _make_call_sheet(version=1)
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    snapshot = service.publish(mock_db, call_sheet.id)

    assert snapshot is not None
    assert snapshot.readiness_snapshot["readiness_score"] == 85.0


def test_publish_raises_threshold_error_when_below_70():
    """publish() raises ReadinessThresholdError when score < 70."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(50.0)

    call_sheet = _make_call_sheet()
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    with pytest.raises(ReadinessThresholdError) as exc_info:
        service.publish(mock_db, call_sheet.id)

    assert exc_info.value.score == 50.0
    assert exc_info.value.threshold == READINESS_THRESHOLD


def test_snapshot_captures_version_at_publish_time():
    """Snapshot.version matches call_sheet.version at the moment of publish."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(80.0)

    call_sheet = _make_call_sheet(version=3)
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    snapshot = service.publish(mock_db, call_sheet.id)

    assert snapshot.version == 3


def test_publish_flips_published_true():
    """publish() sets call_sheet.published = True."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(75.0)

    call_sheet = _make_call_sheet()
    assert call_sheet.published is False

    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    service.publish(mock_db, call_sheet.id)

    assert call_sheet.published is True


def test_publish_increments_version():
    """publish() increments call_sheet.version by 1."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(90.0)

    call_sheet = _make_call_sheet(version=1)
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    service.publish(mock_db, call_sheet.id)

    assert call_sheet.version == 2


def test_snapshot_stores_readiness_json_correctly():
    """Snapshot readiness_snapshot is a complete dict with all expected keys."""
    mock_engine = MagicMock()
    result = _make_result(78.5)
    mock_engine.calculate.return_value = result

    call_sheet = _make_call_sheet()
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    snapshot = service.publish(mock_db, call_sheet.id)

    snap_data = snapshot.readiness_snapshot
    assert snap_data["readiness_score"] == 78.5
    assert snap_data["is_ready"] is True
    assert "sub_scores" in snap_data
    assert "computed_at" in snap_data
    assert "threshold" in snap_data
    assert snap_data["threshold"] == READINESS_THRESHOLD
    assert "weights" in snap_data


def test_snapshot_readiness_is_immutable_after_publish():
    """Snapshot.readiness_snapshot is a copy — changing call_sheet.readiness_snapshot
    after publish does NOT affect the snapshot's stored score."""
    mock_engine = MagicMock()
    mock_engine.calculate.return_value = _make_result(85.0)

    call_sheet = _make_call_sheet(version=1)
    service, mock_db = _make_service(mock_engine)
    mock_db.get.return_value = call_sheet

    snapshot = service.publish(mock_db, call_sheet.id)
    score_at_publish = snapshot.readiness_snapshot["readiness_score"]

    # Simulate the call_sheet.readiness_snapshot being updated later
    # (e.g., via a recalculate call that changes the live score)
    call_sheet.readiness_snapshot = {"readiness_score": 40.0, "is_ready": False}

    # The snapshot's stored readiness must not change — it's an immutable copy
    assert snapshot.readiness_snapshot["readiness_score"] == score_at_publish
    assert snapshot.readiness_snapshot["readiness_score"] == 85.0

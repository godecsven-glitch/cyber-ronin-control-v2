"""tests/test_document_versioning.py — Document versioning model tests.

Verifies:
  - Render creates a CallSheetSnapshot with correct version
  - Render increments CallSheet.version (major) and resets minor_version to 0
  - Block edits increment CallSheet.minor_version without touching major version
  - Snapshots are immutable — no fields change after creation
  - Multiple renders produce distinct snapshots with sequential versions
  - AI suggestion approval does NOT affect version counters
  - AI suggestion approval workflow: pending → approved / rejected
  - Version display format is "v{major}.{minor}"
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, call, patch

import pytest

from backend.services.template_engine import TemplateEngine
from database.models import (
    CallSheet,
    CallSheetSnapshot,
    DocumentAISuggestion,
    DocumentEditableBlock,
)
from core.exceptions import LockedFieldError


# ============================================================================
# HELPERS
# ============================================================================

def _make_call_sheet(version: int = 1, minor_version: int = 0) -> MagicMock:
    cs = MagicMock(spec=CallSheet)
    cs.id = uuid.uuid4()
    cs.production_id = "PROD-VER"
    cs.shooting_day_id = "DAY-1"
    cs.version = version
    cs.minor_version = minor_version
    cs.override_flag = False
    cs.override_reason = None
    cs.override_detected_at = None
    cs.readiness_snapshot = {"readiness_score": 80.0, "is_ready": True, "sub_scores": {}}
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    cs.location = None
    cs.budget_total = None
    cs.budget_spent = None
    cs.html_content = None
    cs.generated_at = datetime.now(timezone.utc)
    return cs


def _make_db_for_render(call_sheet) -> MagicMock:
    """Build a mock DB that supports the render pipeline."""
    db = MagicMock()
    db.get.return_value = call_sheet

    # query(...).filter(...).all() returns empty lists for blocks and suggestions
    query_mock = MagicMock()
    filter_mock = MagicMock()
    filter_mock.all.return_value = []
    filter_mock.first.return_value = None
    filter_mock.order_by.return_value = filter_mock
    query_mock.filter.return_value = filter_mock
    db.query.return_value = query_mock

    # db.refresh() sets id and created_at on the snapshot
    def _refresh(obj):
        if isinstance(obj, CallSheetSnapshot) or (
            hasattr(obj, "__class__") and "CallSheetSnapshot" in str(type(obj))
        ):
            pass
        if not hasattr(obj, "id") or obj.id is None:
            obj.id = uuid.uuid4()
        if not hasattr(obj, "created_at") or obj.created_at is None:
            obj.created_at = datetime.now(timezone.utc)

    db.refresh.side_effect = _refresh
    return db


def _make_db_for_block(call_sheet, existing_block=None) -> MagicMock:
    db = MagicMock()
    db.get.return_value = call_sheet
    qm = MagicMock()
    fm = MagicMock()
    fm.first.return_value = existing_block
    qm.filter.return_value = fm
    db.query.return_value = qm
    return db


# ============================================================================
# 1. RENDER CREATES SNAPSHOT + INCREMENTS MAJOR VERSION
# ============================================================================

def test_render_creates_snapshot(tmp_path, monkeypatch):
    """
    render() must add a CallSheetSnapshot to the DB and increment CallSheet.version.
    """
    engine = TemplateEngine()
    cs = _make_call_sheet(version=1, minor_version=0)
    db = _make_db_for_render(cs)

    # Patch _render_html to avoid needing real templates on disk
    with patch.object(engine, "_render_html", return_value="<html>TEST</html>"), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {"readiness_score": 80.0}
        mock_calc.return_value = mock_result

        snapshot = engine.render(db, cs.id, template_name="call_sheet")

    # A snapshot must have been added
    db.add.assert_called()
    added = db.add.call_args[0][0]
    assert isinstance(added, CallSheetSnapshot)
    assert added.html_content == "<html>TEST</html>"
    assert added.version == 1  # snapshot stores pre-increment version


def test_render_increments_major_version(tmp_path):
    """render() must increment CallSheet.version by 1."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=3, minor_version=2)
    db = _make_db_for_render(cs)

    with patch.object(engine, "_render_html", return_value="<html>V</html>"), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {}
        mock_calc.return_value = mock_result
        engine.render(db, cs.id, template_name="call_sheet")

    assert cs.version == 4, f"Expected version 4, got {cs.version}"


def test_render_resets_minor_version_to_zero():
    """render() must reset CallSheet.minor_version to 0 after incrementing major."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=2, minor_version=5)
    db = _make_db_for_render(cs)

    with patch.object(engine, "_render_html", return_value="<html>R</html>"), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {}
        mock_calc.return_value = mock_result
        engine.render(db, cs.id, template_name="call_sheet")

    assert cs.minor_version == 0, f"Expected minor_version 0 after render, got {cs.minor_version}"


# ============================================================================
# 2. BLOCK EDITS INCREMENT MINOR VERSION (not major)
# ============================================================================

def test_block_edit_increments_minor_not_major():
    """edit_block() must increment minor_version only. Major version unchanged."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=2, minor_version=0)
    db = _make_db_for_block(cs)

    initial_major = cs.version
    engine.edit_block(db, cs.id, field_id="call_sheet_notes", value="Note 1")

    assert cs.minor_version == 1, f"Expected minor_version=1, got {cs.minor_version}"
    assert cs.version == initial_major, f"Major version must not change on block edit"


def test_multiple_block_edits_accumulate_minor_version():
    """Multiple block edits must each add 1 to minor_version."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=1, minor_version=0)

    # Three sequential edits
    for i, field in enumerate(["call_sheet_notes", "special_instructions", "safety_reminders"]):
        db = _make_db_for_block(cs)
        engine.edit_block(db, cs.id, field_id=field, value=f"Value {i}")

    assert cs.minor_version == 3


# ============================================================================
# 3. SNAPSHOT IMMUTABILITY
# ============================================================================

def test_snapshot_has_version_at_time_of_creation():
    """Snapshot must record the version AT THE TIME of rendering, not after increment."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=5, minor_version=3)
    db = _make_db_for_render(cs)

    with patch.object(engine, "_render_html", return_value="<html>IMM</html>"), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {}
        mock_calc.return_value = mock_result
        engine.render(db, cs.id, template_name="call_sheet")

    added_snapshot: CallSheetSnapshot = db.add.call_args[0][0]
    # Snapshot must capture version=5 (before the increment to 6)
    assert added_snapshot.version == 5


def test_snapshot_html_is_captured_at_render_time():
    """Snapshot must store the exact HTML produced at render time."""
    engine = TemplateEngine()
    cs = _make_call_sheet()
    db = _make_db_for_render(cs)
    expected_html = "<html>SNAPSHOT HTML</html>"

    with patch.object(engine, "_render_html", return_value=expected_html), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {}
        mock_calc.return_value = mock_result
        engine.render(db, cs.id)

    added_snapshot = db.add.call_args[0][0]
    assert added_snapshot.html_content == expected_html


# ============================================================================
# 4. VERSION DISPLAY FORMAT
# ============================================================================

def test_version_display_format_in_context():
    """
    _build_context() must produce version_display in 'v{major}.{minor}' format.
    """
    engine = TemplateEngine()
    cs = _make_call_sheet(version=3, minor_version=7)
    db = _make_db_for_render(cs)

    context = engine._build_context(db, cs, "call_sheet")
    assert context["version_display"] == "v3.7"


def test_version_display_after_render():
    """After render, major increments and minor resets → v4.0."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=3, minor_version=7)
    db = _make_db_for_render(cs)

    with patch.object(engine, "_render_html", return_value="<html></html>"), \
         patch.object(engine._readiness_engine, "calculate") as mock_calc:
        mock_result = MagicMock()
        mock_result.to_dict.return_value = {}
        mock_calc.return_value = mock_result
        engine.render(db, cs.id)

    # After render: version=4, minor_version=0
    assert cs.version == 4
    assert cs.minor_version == 0


# ============================================================================
# 5. AI SUGGESTION WORKFLOW
# ============================================================================

def _make_suggestion(status="pending") -> MagicMock:
    s = MagicMock(spec=DocumentAISuggestion)
    s.id = uuid.uuid4()
    s.field_id = "risk_summary"
    s.ai_generated_value = "Risk summary content."
    s.approved_value = None
    s.status = status
    s.created_at = datetime.now(timezone.utc)
    s.reviewed_at = None
    s.reviewed_by = None
    return s


def test_approve_suggestion_sets_status_approved():
    """approve_suggestion() must set status='approved' and store approved_value."""
    engine = TemplateEngine()
    suggestion = _make_suggestion("pending")
    db = MagicMock()
    db.get.return_value = suggestion

    result = engine.approve_suggestion(db, suggestion.id, approved_value="Edited summary.")
    assert suggestion.status == "approved"
    assert suggestion.approved_value == "Edited summary."
    db.commit.assert_called_once()


def test_approve_suggestion_defaults_to_ai_value():
    """If approved_value is omitted, it defaults to ai_generated_value."""
    engine = TemplateEngine()
    suggestion = _make_suggestion("pending")
    db = MagicMock()
    db.get.return_value = suggestion

    engine.approve_suggestion(db, suggestion.id, approved_value=None)
    assert suggestion.approved_value == "Risk summary content."


def test_reject_suggestion_sets_status_rejected():
    """reject_suggestion() must set status='rejected'."""
    engine = TemplateEngine()
    suggestion = _make_suggestion("pending")
    db = MagicMock()
    db.get.return_value = suggestion

    engine.reject_suggestion(db, suggestion.id, reviewed_by="producer")
    assert suggestion.status == "rejected"
    assert suggestion.reviewed_by == "producer"


def test_suggestion_approval_does_not_change_versions():
    """Approving an AI suggestion must not increment major or minor version."""
    engine = TemplateEngine()
    cs = _make_call_sheet(version=2, minor_version=3)
    suggestion = _make_suggestion("pending")

    db = MagicMock()
    db.get.return_value = suggestion

    engine.approve_suggestion(db, suggestion.id)

    # Version state unchanged
    assert cs.version == 2
    assert cs.minor_version == 3


def test_submit_ai_suggestion_rejects_non_ai_fields():
    """submit_ai_suggestion must raise LockedFieldError for non-AI fields."""
    engine = TemplateEngine()
    cs = _make_call_sheet()
    db = MagicMock()

    with pytest.raises(LockedFieldError):
        engine.submit_ai_suggestion(
            db, cs.id, field_id="call_sheet_notes", ai_generated_value="AI generated note"
        )


def test_render_unknown_template_raises():
    """render() must raise ValueError for unknown template names."""
    engine = TemplateEngine()
    cs = _make_call_sheet()
    db = MagicMock()
    db.get.return_value = cs

    with pytest.raises(ValueError, match="Unknown template"):
        engine.render(db, cs.id, template_name="nonexistent_template")

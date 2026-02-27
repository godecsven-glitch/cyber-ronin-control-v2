"""tests/test_structured_editing.py — Controlled editing system tests.

Verifies:
  - SYSTEM_LOCKED field cannot be modified (LockedFieldError)
  - DATA_BOUND field cannot be modified (LockedFieldError)
  - AI_SUGGESTED_BLOCK field cannot be edited via edit_block (LockedFieldError)
  - STRUCTURED_EDITABLE_BLOCK edit creates/updates block record
  - Revision number increments on each edit
  - previous_value is set correctly after first edit
  - Character limit enforced (EditableBlockTooLongError)
  - notice_body has extended character limit
  - minor_version increments on each block edit
  - reset_block deletes block and increments minor_version
  - get_block returns None if no block exists
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from backend.services.template_engine import TemplateEngine
from core.constants import EDITABLE_BLOCK_MAX_CHARS, EDITABLE_BLOCK_MAX_CHARS_NOTICE
from core.exceptions import EditableBlockTooLongError, LockedFieldError
from database.models import CallSheet, DocumentEditableBlock


# ============================================================================
# FIXTURES
# ============================================================================

def _make_call_sheet(override_flag: bool = False) -> CallSheet:
    cs = MagicMock(spec=CallSheet)
    cs.id = uuid.uuid4()
    cs.production_id = "PROD-001"
    cs.shooting_day_id = "DAY-1"
    cs.version = 1
    cs.minor_version = 0
    cs.override_flag = override_flag
    cs.override_reason = None
    cs.override_detected_at = None
    cs.readiness_snapshot = None
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    cs.location = None
    cs.budget_total = None
    cs.budget_spent = None
    cs.generated_at = datetime.now(timezone.utc)
    return cs


def _make_db(call_sheet: CallSheet, existing_block=None) -> MagicMock:
    """Build a mock SQLAlchemy session for block editing tests."""
    db = MagicMock()
    db.get.return_value = call_sheet

    query_mock = MagicMock()
    filter_mock = MagicMock()
    filter_mock.first.return_value = existing_block
    query_mock.filter.return_value = filter_mock
    db.query.return_value = query_mock

    return db


@pytest.fixture
def engine():
    return TemplateEngine()


# ============================================================================
# 1. LOCKED FIELD — SYSTEM_LOCKED
# ============================================================================

@pytest.mark.parametrize("field_id", [
    "readiness_score",
    "budget_variance_pct",
    "version",
    "generated_at",
])
def test_system_locked_field_raises_error(engine, field_id):
    """Editing a SYSTEM_LOCKED field must raise LockedFieldError."""
    cs = _make_call_sheet()
    db = _make_db(cs)
    with pytest.raises(LockedFieldError) as exc_info:
        engine.edit_block(db, cs.id, field_id=field_id, value="hacked")
    assert field_id in str(exc_info.value)
    assert "SYSTEM_LOCKED" in str(exc_info.value)


# ============================================================================
# 2. LOCKED FIELD — DATA_BOUND
# ============================================================================

@pytest.mark.parametrize("field_id", [
    "crew_names",
    "location_address",
    "equipment_assignments",
    "production_id",
])
def test_data_bound_field_raises_error(engine, field_id):
    """Editing a DATA_BOUND field must raise LockedFieldError."""
    cs = _make_call_sheet()
    db = _make_db(cs)
    with pytest.raises(LockedFieldError) as exc_info:
        engine.edit_block(db, cs.id, field_id=field_id, value="injected")
    assert field_id in str(exc_info.value)
    assert "DATA_BOUND" in str(exc_info.value)


# ============================================================================
# 3. LOCKED FIELD — AI_SUGGESTED_BLOCK (must use suggestions endpoint)
# ============================================================================

@pytest.mark.parametrize("field_id", [
    "risk_summary",
    "weather_advisory",
    "safety_narrative",
])
def test_ai_suggested_field_raises_locked_error_in_edit_block(engine, field_id):
    """AI_SUGGESTED_BLOCK fields must not be editable via edit_block."""
    cs = _make_call_sheet()
    db = _make_db(cs)
    with pytest.raises(LockedFieldError):
        engine.edit_block(db, cs.id, field_id=field_id, value="AI content bypass")


# ============================================================================
# 4. STRUCTURED_EDITABLE_BLOCK — first write (create)
# ============================================================================

def test_edit_block_creates_new_block(engine):
    """First edit of a field should create a new block with revision_number=1."""
    cs = _make_call_sheet()
    db = _make_db(cs, existing_block=None)

    block = engine.edit_block(
        db, cs.id, field_id="call_sheet_notes", value="Day one notes."
    )

    # Block was added to DB
    db.add.assert_called_once()
    db.commit.assert_called_once()

    added_block = db.add.call_args[0][0]
    assert isinstance(added_block, DocumentEditableBlock)
    assert added_block.field_id == "call_sheet_notes"
    assert added_block.current_value == "Day one notes."
    assert added_block.previous_value is None
    assert added_block.revision_number == 1


def test_edit_block_increments_minor_version(engine):
    """Each successful edit must increment CallSheet.minor_version."""
    cs = _make_call_sheet()
    initial_minor = cs.minor_version
    db = _make_db(cs, existing_block=None)

    engine.edit_block(db, cs.id, field_id="call_sheet_notes", value="Updated")

    assert cs.minor_version == initial_minor + 1


# ============================================================================
# 5. STRUCTURED_EDITABLE_BLOCK — update existing (revision)
# ============================================================================

def test_edit_block_updates_existing_and_shifts_value(engine):
    """Subsequent edit: current_value → previous_value, revision_number += 1."""
    cs = _make_call_sheet()

    existing = MagicMock(spec=DocumentEditableBlock)
    existing.field_id = "call_sheet_notes"
    existing.current_value = "Original notes."
    existing.revision_number = 1

    db = _make_db(cs, existing_block=existing)

    engine.edit_block(
        db, cs.id, field_id="call_sheet_notes", value="Revised notes."
    )

    assert existing.previous_value == "Original notes."
    assert existing.current_value == "Revised notes."
    assert existing.revision_number == 2
    db.commit.assert_called_once()


def test_revision_number_increments_on_each_edit(engine):
    """Multiple successive edits must each increment revision_number."""
    cs = _make_call_sheet()

    existing = MagicMock(spec=DocumentEditableBlock)
    existing.field_id = "special_instructions"
    existing.current_value = "v1"
    existing.revision_number = 5

    db = _make_db(cs, existing_block=existing)
    engine.edit_block(db, cs.id, field_id="special_instructions", value="v2")
    assert existing.revision_number == 6


# ============================================================================
# 6. CHARACTER LIMIT
# ============================================================================

def test_value_exceeding_max_chars_raises_error(engine):
    """Value longer than EDITABLE_BLOCK_MAX_CHARS must raise EditableBlockTooLongError."""
    cs = _make_call_sheet()
    db = _make_db(cs)
    oversized_value = "x" * (EDITABLE_BLOCK_MAX_CHARS + 1)

    with pytest.raises(EditableBlockTooLongError) as exc_info:
        engine.edit_block(db, cs.id, field_id="call_sheet_notes", value=oversized_value)

    assert "call_sheet_notes" in str(exc_info.value)
    assert str(EDITABLE_BLOCK_MAX_CHARS) in str(exc_info.value)


def test_value_at_exact_limit_is_accepted(engine):
    """Value exactly at EDITABLE_BLOCK_MAX_CHARS must be accepted."""
    cs = _make_call_sheet()
    db = _make_db(cs, existing_block=None)
    exact_value = "x" * EDITABLE_BLOCK_MAX_CHARS
    # Should not raise
    engine.edit_block(db, cs.id, field_id="call_sheet_notes", value=exact_value)


def test_notice_body_has_extended_limit(engine):
    """notice_body field must accept values up to EDITABLE_BLOCK_MAX_CHARS_NOTICE."""
    cs = _make_call_sheet()
    db = _make_db(cs, existing_block=None)
    # Value between standard limit and notice limit
    value = "x" * (EDITABLE_BLOCK_MAX_CHARS + 100)
    # Should not raise (notice_body has extended limit)
    engine.edit_block(db, cs.id, field_id="notice_body", value=value)


def test_notice_body_over_extended_limit_raises(engine):
    """notice_body value exceeding EDITABLE_BLOCK_MAX_CHARS_NOTICE must raise."""
    cs = _make_call_sheet()
    db = _make_db(cs)
    oversized = "x" * (EDITABLE_BLOCK_MAX_CHARS_NOTICE + 1)
    with pytest.raises(EditableBlockTooLongError):
        engine.edit_block(db, cs.id, field_id="notice_body", value=oversized)


# ============================================================================
# 7. RESET BLOCK
# ============================================================================

def test_reset_block_deletes_existing(engine):
    """reset_block must delete the block record and increment minor_version."""
    cs = _make_call_sheet()

    existing = MagicMock(spec=DocumentEditableBlock)
    db = _make_db(cs, existing_block=existing)

    initial_minor = cs.minor_version
    engine.reset_block(db, cs.id, "call_sheet_notes")

    db.delete.assert_called_once_with(existing)
    db.commit.assert_called_once()
    assert cs.minor_version == initial_minor + 1


def test_reset_block_no_op_if_no_block(engine):
    """reset_block on a non-existent field must silently succeed (no delete)."""
    cs = _make_call_sheet()
    db = _make_db(cs, existing_block=None)
    engine.reset_block(db, cs.id, "call_sheet_notes")
    db.delete.assert_not_called()


# ============================================================================
# 8. GET BLOCK
# ============================================================================

def test_get_block_returns_none_if_not_found(engine):
    """get_block must return None if no block exists for the field."""
    cs = _make_call_sheet()
    db = _make_db(cs, existing_block=None)
    result = engine.get_block(db, cs.id, "call_sheet_notes")
    assert result is None


def test_get_block_returns_existing(engine):
    """get_block must return the existing block when found."""
    cs = _make_call_sheet()
    existing = MagicMock(spec=DocumentEditableBlock)
    db = _make_db(cs, existing_block=existing)
    result = engine.get_block(db, cs.id, "call_sheet_notes")
    assert result is existing

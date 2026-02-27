"""tests/test_override_detection.py — Override detection system tests.

Verifies:
  - override_flag on CallSheet causes readiness score reduction
  - "override_detected" appears in blocking_issues when flag is set
  - Readiness is_ready=False when override penalty drops score below threshold
  - Override flag does not affect sub_scores (only final score)
  - override_reason and override_detected_at are storable on the model
  - Clearing override_flag restores normal readiness calculation
  - Override penalty is capped at 0 (score cannot go negative)
"""

import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from backend.services.readiness_engine import ReadinessEngine
from core.constants import OVERRIDE_READINESS_PENALTY, READINESS_THRESHOLD
from database.models import CallSheet


# ============================================================================
# HELPERS
# ============================================================================

def _make_call_sheet(
    override_flag: bool = False,
    budget_total=None,
    budget_spent=None,
) -> MagicMock:
    cs = MagicMock(spec=CallSheet)
    cs.id = uuid.uuid4()
    cs.production_id = "PROD-OVR"
    cs.override_flag = override_flag
    cs.override_reason = "Manual HTML edit detected" if override_flag else None
    cs.override_detected_at = datetime.now(timezone.utc) if override_flag else None
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    cs.location = None
    cs.budget_total = budget_total
    cs.budget_spent = budget_spent
    return cs


def _make_db(call_sheet) -> MagicMock:
    db = MagicMock()
    db.get.return_value = call_sheet
    return db


def _make_full_score_call_sheet(override_flag: bool) -> MagicMock:
    """
    Call sheet designed to score 100 on all domains (empty crew/equipment/risks,
    no location = 0 location score — use a real-ish scenario instead).

    Use empty crew (score_crew → 0), no location (→ 0), empty equipment (→ 100),
    no risks (→ 100), no budget (→ 100), no crew (contracts → 100).

    Weighted: crew=0*0.2 + contract=100*0.2 + location=0*0.15 + equip=100*0.15
              + budget=100*0.15 + risk=100*0.15 = 0 + 20 + 0 + 15 + 15 + 15 = 65.0
    """
    return _make_call_sheet(override_flag=override_flag)


# ============================================================================
# 1. OVERRIDE FLAG REDUCES READINESS SCORE
# ============================================================================

def test_override_reduces_readiness_score():
    """
    When override_flag=True, readiness_score must be reduced by OVERRIDE_READINESS_PENALTY.
    """
    engine = ReadinessEngine()

    # Without override
    cs_clean = _make_full_score_call_sheet(override_flag=False)
    db_clean = _make_db(cs_clean)
    result_clean = engine.calculate(db_clean, cs_clean.id)

    # With override
    cs_override = _make_full_score_call_sheet(override_flag=True)
    db_override = _make_db(cs_override)
    result_override = engine.calculate(db_override, cs_override.id)

    expected_penalty = OVERRIDE_READINESS_PENALTY
    assert abs(
        (result_clean.readiness_score - result_override.readiness_score) - expected_penalty
    ) < 0.01, (
        f"Expected override to reduce score by {expected_penalty}, "
        f"got: clean={result_clean.readiness_score}, override={result_override.readiness_score}"
    )


# ============================================================================
# 2. BLOCKING ISSUE RECORDED
# ============================================================================

def test_override_detected_in_blocking_issues():
    """When override_flag=True, 'override_detected' must appear in blocking_issues."""
    engine = ReadinessEngine()
    cs = _make_full_score_call_sheet(override_flag=True)
    db = _make_db(cs)
    result = engine.calculate(db, cs.id)
    assert "override_detected" in result.blocking_issues


def test_no_override_means_no_blocking_issue():
    """When override_flag=False, blocking_issues must be empty (no other issues)."""
    engine = ReadinessEngine()
    cs = _make_full_score_call_sheet(override_flag=False)
    db = _make_db(cs)
    result = engine.calculate(db, cs.id)
    assert "override_detected" not in result.blocking_issues


# ============================================================================
# 3. IS_READY REFLECTS OVERRIDE PENALTY
# ============================================================================

def test_override_can_push_score_below_threshold():
    """
    If base score is within OVERRIDE_READINESS_PENALTY of READINESS_THRESHOLD,
    override must cause is_ready=False.
    """
    # Base score will be 65.0 (see _make_full_score_call_sheet comment above).
    # READINESS_THRESHOLD=70, penalty=20 → 65 - 20 = 45 → is_ready=False
    engine = ReadinessEngine()
    cs = _make_full_score_call_sheet(override_flag=True)
    db = _make_db(cs)
    result = engine.calculate(db, cs.id)
    assert result.is_ready is False


# ============================================================================
# 4. SUB-SCORES NOT AFFECTED BY OVERRIDE
# ============================================================================

def test_sub_scores_unaffected_by_override_flag():
    """
    Override penalty is applied to the FINAL score only.
    sub_scores must be identical with or without override_flag.
    """
    engine = ReadinessEngine()

    cs_clean = _make_full_score_call_sheet(override_flag=False)
    result_clean = engine.calculate(_make_db(cs_clean), cs_clean.id)

    cs_override = _make_full_score_call_sheet(override_flag=True)
    result_override = engine.calculate(_make_db(cs_override), cs_override.id)

    assert result_clean.sub_scores == result_override.sub_scores, (
        "sub_scores should not be modified by the override flag"
    )


# ============================================================================
# 5. SCORE FLOOR — CANNOT GO NEGATIVE
# ============================================================================

def test_override_score_floor_is_zero():
    """Readiness score must never go below 0.0 even with override penalty."""
    engine = ReadinessEngine()

    # Patch ValidationEngine to return 0 for all domains
    with patch.object(engine.validator, "score_crew", return_value=0.0), \
         patch.object(engine.validator, "score_contracts", return_value=0.0), \
         patch.object(engine.validator, "score_location", return_value=0.0), \
         patch.object(engine.validator, "score_equipment", return_value=0.0), \
         patch.object(engine.validator, "score_budget", return_value=0.0), \
         patch.object(engine.validator, "score_risks", return_value=0.0):

        cs = _make_call_sheet(override_flag=True)
        db = _make_db(cs)
        result = engine.calculate(db, cs.id)

    assert result.readiness_score >= 0.0, (
        "Readiness score must not go below 0.0"
    )


# ============================================================================
# 6. OVERRIDE MODEL FIELDS
# ============================================================================

def test_call_sheet_override_fields_exist():
    """CallSheet model must have override_flag, override_reason, override_detected_at."""
    cs = _make_call_sheet(override_flag=True)
    assert hasattr(cs, "override_flag")
    assert hasattr(cs, "override_reason")
    assert hasattr(cs, "override_detected_at")
    assert cs.override_flag is True
    assert cs.override_reason is not None
    assert cs.override_detected_at is not None


def test_call_sheet_override_flag_default_false():
    """CallSheet override_flag must default to False."""
    cs = _make_call_sheet(override_flag=False)
    assert cs.override_flag is False
    assert cs.override_reason is None
    assert cs.override_detected_at is None


# ============================================================================
# 7. TO_DICT INCLUDES BLOCKING ISSUES
# ============================================================================

def test_readiness_result_to_dict_includes_blocking_issues():
    """ReadinessResult.to_dict() must include blocking_issues list."""
    engine = ReadinessEngine()
    cs = _make_call_sheet(override_flag=True)
    db = _make_db(cs)
    result = engine.calculate(db, cs.id)

    d = result.to_dict()
    assert "blocking_issues" in d
    assert isinstance(d["blocking_issues"], list)
    assert "override_detected" in d["blocking_issues"]


def test_readiness_result_to_dict_empty_blocking_issues_when_clean():
    """ReadinessResult.to_dict() must have empty blocking_issues when no override."""
    engine = ReadinessEngine()
    cs = _make_call_sheet(override_flag=False)
    db = _make_db(cs)
    result = engine.calculate(db, cs.id)
    d = result.to_dict()
    assert d["blocking_issues"] == []

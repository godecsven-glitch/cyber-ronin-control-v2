"""Tests for ReadinessEngine — 5 weighted aggregation tests.

Injects a mock ValidationEngine to control sub-scores precisely.
Mocks the DB session — no Postgres required.
Verifies: weight math, threshold logic, is_ready flag, sub_scores population.
"""

import uuid
from unittest.mock import MagicMock

import pytest

from backend.services.readiness_engine import ReadinessEngine
from core.constants import READINESS_THRESHOLD, WEIGHTS


def _make_engine_with_scores(
    crew: float,
    contract: float,
    location: float,
    equipment: float,
    budget: float,
    risk: float,
) -> tuple[ReadinessEngine, MagicMock]:
    """
    Build a ReadinessEngine with a mock validator returning the given sub-scores,
    and a mock DB session returning a mock CallSheet.

    Returns (engine, mock_db).
    """
    mock_validator = MagicMock()
    mock_validator.score_crew.return_value = crew
    mock_validator.score_contracts.return_value = contract
    mock_validator.score_location.return_value = location
    mock_validator.score_equipment.return_value = equipment
    mock_validator.score_budget.return_value = budget
    mock_validator.score_risks.return_value = risk

    engine = ReadinessEngine(validation_engine=mock_validator)

    mock_call_sheet = MagicMock()
    mock_call_sheet.crew = []
    mock_call_sheet.equipment = []
    mock_call_sheet.risks = []
    mock_call_sheet.location = None
    mock_call_sheet.budget_total = None
    mock_call_sheet.budget_spent = None
    mock_call_sheet.override_flag = False  # Phase 20: explicit False to prevent penalty

    mock_db = MagicMock()
    mock_db.get.return_value = mock_call_sheet

    return engine, mock_db


def _expected_score(crew, contract, location, equipment, budget, risk) -> float:
    """Reference implementation of the weighted sum for test assertions."""
    return round(
        crew * WEIGHTS["crew"]
        + contract * WEIGHTS["contract"]
        + location * WEIGHTS["location"]
        + equipment * WEIGHTS["equipment"]
        + budget * WEIGHTS["budget"]
        + risk * WEIGHTS["risk"],
        2,
    )


# ===========================================================================
# TEST CASES
# ===========================================================================


def test_all_domains_at_100_gives_readiness_100():
    """All sub-scores at 100 → readiness 100.0, is_ready True."""
    engine, mock_db = _make_engine_with_scores(100, 100, 100, 100, 100, 100)
    result = engine.calculate(mock_db, uuid.uuid4())

    assert result.readiness_score == 100.0
    assert result.is_ready is True
    assert result.sub_scores == {
        "crew": 100,
        "contract": 100,
        "location": 100,
        "equipment": 100,
        "budget": 100,
        "risk": 100,
    }


def test_one_domain_at_zero_produces_correct_weighted_drop():
    """Crew=0, all others=100 → readiness drops by crew weight (20%)."""
    engine, mock_db = _make_engine_with_scores(0, 100, 100, 100, 100, 100)
    result = engine.calculate(mock_db, uuid.uuid4())

    expected = _expected_score(0, 100, 100, 100, 100, 100)
    # 0*0.20 + 100*0.20 + 100*0.15 + 100*0.15 + 100*0.15 + 100*0.15 = 80.0
    assert result.readiness_score == expected
    assert result.readiness_score == 80.0
    assert result.is_ready is True


def test_below_threshold_populates_is_ready_false():
    """All domains at 50 → readiness 50.0, is_ready False."""
    engine, mock_db = _make_engine_with_scores(50, 50, 50, 50, 50, 50)
    result = engine.calculate(mock_db, uuid.uuid4())

    expected = _expected_score(50, 50, 50, 50, 50, 50)
    assert result.readiness_score == expected
    assert result.readiness_score == 50.0
    assert result.is_ready is False
    assert result.readiness_score < READINESS_THRESHOLD


def test_exactly_at_threshold_is_allowed():
    """All domains at 70 → readiness exactly 70.0, is_ready True."""
    engine, mock_db = _make_engine_with_scores(70, 70, 70, 70, 70, 70)
    result = engine.calculate(mock_db, uuid.uuid4())

    expected = _expected_score(70, 70, 70, 70, 70, 70)
    assert result.readiness_score == expected
    assert result.readiness_score == READINESS_THRESHOLD
    assert result.is_ready is True


def test_high_risk_heavy_penalty_aggregates_correctly():
    """Risk=0, all others=100 → readiness 85.0 (risk weight = 15%)."""
    engine, mock_db = _make_engine_with_scores(100, 100, 100, 100, 100, 0)
    result = engine.calculate(mock_db, uuid.uuid4())

    expected = _expected_score(100, 100, 100, 100, 100, 0)
    # 100*0.20 + 100*0.20 + 100*0.15 + 100*0.15 + 100*0.15 + 0*0.15 = 85.0
    assert result.readiness_score == expected
    assert result.readiness_score == 85.0
    assert result.is_ready is True
    assert result.sub_scores["risk"] == 0

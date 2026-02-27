"""Tests for ValidationEngine — 19 deterministic unit tests.

All formulas verified against core/constants.py.
No DB, no mocking. Pure object fixtures with ORM model instantiation.
"""

from decimal import Decimal

import pytest

from backend.services.validation_engine import ValidationEngine
from database.models import CrewMember, Equipment, Location, Risk


@pytest.fixture
def engine():
    return ValidationEngine()


# ===========================================================================
# CREW SCORING (3 tests)
# ===========================================================================


def test_crew_fully_staffed_scores_100(engine):
    """3 crew across 3 departments, all are department heads → 100."""
    crew = [
        CrewMember(name="Alice", role="DP", department="Camera", is_department_head=True, contract_signed=True),
        CrewMember(name="Bob", role="Gaffer", department="Lighting", is_department_head=True, contract_signed=True),
        CrewMember(name="Carol", role="Sound", department="Audio", is_department_head=True, contract_signed=True),
    ]
    # roles_filled_pct = 3/3 * 100 = 100
    # dept_heads_expected = 3, dept_heads_filled = 3, dept_heads_pct = 100
    # score = (100 * 0.6) + (100 * 0.4) = 100.0
    assert engine.score_crew(crew, total_roles=3) == 100.0


def test_crew_zero_total_roles_scores_0(engine):
    """No roles defined → 0 (no crew expected, nothing to score)."""
    assert engine.score_crew([], total_roles=0) == 0.0


def test_crew_missing_department_head_applies_penalty(engine):
    """2 crew across 2 departments but only 1 is a dept head → 80.0."""
    crew = [
        CrewMember(name="Alice", role="DP", department="Camera", is_department_head=True, contract_signed=True),
        CrewMember(name="Bob", role="Boom", department="Audio", is_department_head=False, contract_signed=True),
    ]
    # roles_filled_pct = 2/2 * 100 = 100
    # dept_heads_expected = 2 (Camera, Audio), dept_heads_filled = 1
    # dept_heads_pct = 1/2 * 100 = 50
    # score = (100 * 0.6) + (50 * 0.4) = 60 + 20 = 80.0
    assert engine.score_crew(crew, total_roles=2) == 80.0


# ===========================================================================
# CONTRACT SCORING (1 test)
# ===========================================================================


def test_contracts_partial_coverage_correct_percentage(engine):
    """2 of 4 crew have signed contracts → 50.0."""
    crew = [
        CrewMember(name="A", role="r", department="d", is_department_head=False, contract_signed=True),
        CrewMember(name="B", role="r", department="d", is_department_head=False, contract_signed=True),
        CrewMember(name="C", role="r", department="d", is_department_head=False, contract_signed=False),
        CrewMember(name="D", role="r", department="d", is_department_head=False, contract_signed=False),
    ]
    assert engine.score_contracts(crew) == 50.0


# ===========================================================================
# LOCATION SCORING (4 tests)
# ===========================================================================


def test_location_fully_compliant_scores_100(engine):
    """Permit approved + insurance verified + compliance compliant → 100."""
    loc = Location(
        name="Studio A",
        permit_status="approved",
        insurance_verified=True,
        compliance_status="compliant",
    )
    # 40 + 30 + 30 = 100; no caps triggered
    assert engine.score_location(loc) == 100.0


def test_location_missing_permit_capped_at_50(engine):
    """Insurance + compliance present but permit pending → capped at 50."""
    loc = Location(
        name="Rooftop",
        permit_status="pending",
        insurance_verified=True,
        compliance_status="compliant",
    )
    # 0 + 30 + 30 = 60; capped at LOCATION_NO_PERMIT_CAP (50)
    assert engine.score_location(loc) == 50.0


def test_location_missing_insurance_capped_at_40(engine):
    """Permit approved + compliance compliant but no insurance → capped at 40."""
    loc = Location(
        name="Warehouse",
        permit_status="approved",
        insurance_verified=False,
        compliance_status="compliant",
    )
    # 40 + 0 + 30 = 70; capped at LOCATION_NO_INSURANCE_CAP (40)
    assert engine.score_location(loc) == 40.0


def test_location_all_missing_scores_0(engine):
    """No permit, no insurance, not compliant → 0."""
    loc = Location(
        name="Empty Lot",
        permit_status="pending",
        insurance_verified=False,
        compliance_status="pending",
    )
    # 0 + 0 + 0 = 0; both caps apply → min(0, 50) = 0, min(0, 40) = 0
    assert engine.score_location(loc) == 0.0


# ===========================================================================
# EQUIPMENT SCORING (3 tests)
# ===========================================================================


def test_equipment_no_items_scores_100(engine):
    """Empty equipment list → 100 (nothing to assign, no issues)."""
    assert engine.score_equipment([]) == 100.0


def test_equipment_unassigned_percentage_reduces_score(engine):
    """1 of 2 items unassigned, no conflict → score 50.0."""
    gear = [
        Equipment(name="Camera A", assigned=True, conflict_flag=False),
        Equipment(name="Lens Kit", assigned=False, conflict_flag=False),
    ]
    # unassigned_pct = 1/2 * 100 = 50; score = 100 - 50 = 50.0
    assert engine.score_equipment(gear) == 50.0


def test_equipment_conflict_flag_applies_penalty(engine):
    """1 item assigned but conflict_flag=True → score 60.0."""
    gear = [
        Equipment(name="Camera A", assigned=True, conflict_flag=True),
    ]
    # unassigned_pct = 0; score = 100 - 0 - 40 = 60.0
    assert engine.score_equipment(gear) == 60.0


# ===========================================================================
# BUDGET SCORING (4 tests)
# ===========================================================================


def test_budget_variance_under_5pct_scores_100(engine):
    """2% variance → 100."""
    assert engine.score_budget(Decimal("100"), Decimal("102")) == 100.0


def test_budget_variance_7pct_scores_80(engine):
    """7% variance → 80 (tier: ≤10%)."""
    assert engine.score_budget(Decimal("100"), Decimal("107")) == 80.0


def test_budget_variance_15pct_scores_60(engine):
    """15% variance → 60 (tier: ≤20%)."""
    assert engine.score_budget(Decimal("100"), Decimal("115")) == 60.0


def test_budget_variance_over_20pct_scores_40(engine):
    """25% variance → 40 (floor: >20%)."""
    assert engine.score_budget(Decimal("100"), Decimal("125")) == 40.0


# ===========================================================================
# RISK SCORING (4 tests)
# ===========================================================================


def test_risks_no_risks_scores_100(engine):
    """Empty risk list → 100."""
    assert engine.score_risks([]) == 100.0


def test_risks_one_high_open_applies_penalty(engine):
    """1 open high-severity risk → 100 - 20 = 80."""
    risks = [Risk(description="Rain delay", severity="high", status="open")]
    assert engine.score_risks(risks) == 80.0


def test_risks_two_high_one_medium_stacks_correctly(engine):
    """2 high + 1 medium open → 100 - (20+20+10) = 50."""
    risks = [
        Risk(description="Fire hazard", severity="high", status="open"),
        Risk(description="Power outage", severity="high", status="open"),
        Risk(description="Noise complaint", severity="medium", status="open"),
    ]
    assert engine.score_risks(risks) == 50.0


def test_risks_all_resolved_scores_100(engine):
    """All risks resolved → 100 (only open risks incur penalties)."""
    risks = [
        Risk(description="Old issue", severity="high", status="resolved"),
        Risk(description="Another old issue", severity="medium", status="resolved"),
    ]
    assert engine.score_risks(risks) == 100.0

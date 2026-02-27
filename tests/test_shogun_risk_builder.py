"""Tests for backend/services/shogun_risk_builder.py — Phase 24 Risk Matrix Builder.

Coverage (8 tests):
  1. Agent declared_risks are included in the risk matrix
  2. KAITO SINGLE_POINT_FAILURE_RISK=YES generates HIGH TECHNICAL risk
  3. AKIRA MARGIN_RISK_LEVEL=HIGH generates HIGH FINANCIAL risk
  4. MEGA complexity generates standing TECHNICAL + LOGISTICAL entries
  5. WARNING-severity tension resolution generates a risk entry
  6. Empty domain outputs returns empty or minimal list
  7. HIGH schedule density generates LOGISTICAL risk
  8. Declared risks with duplicate descriptions are deduplicated

No mocks required — pure Python functions.
"""

import pytest

from api.models.shogun_schemas import (
    DeclaredRisk,
    DomainOutput,
    ProductionClassification,
    RiskEntry,
    TensionResolution,
)
from backend.services import shogun_risk_builder as risk_builder


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _classification(complexity="MEDIUM", archetype="RUN_AND_GUN", budget_pressure="MEDIUM"):
    return ProductionClassification(
        complexity=complexity,
        archetype=archetype,
        budget_pressure=budget_pressure,
    )


def _domain_output(domain, declared_risks=None, gates=None, structured_output=None):
    return DomainOutput(
        domain=domain,
        summary=f"{domain} summary.",
        structured_output=structured_output or {},
        cross_domain_tensions=[],
        declared_risks=declared_risks or [],
        validation_gates=gates or {},
        confidence=0.9,
        revision_required=False,
    )


def _empty_outputs():
    return {
        "TECHNICAL": _domain_output("TECHNICAL"),
        "CREATIVE": _domain_output("CREATIVE"),
        "LOGISTICS": _domain_output("LOGISTICS"),
        "FINANCE": _domain_output("FINANCE"),
    }


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_agent_declared_risks_included():
    """Risks declared by agents appear in the output risk matrix."""
    outputs = _empty_outputs()
    outputs["TECHNICAL"] = _domain_output(
        "TECHNICAL",
        declared_risks=[
            DeclaredRisk(
                type="TECHNICAL",
                description="Wireless audio dropout risk in RF-congested venue",
                likelihood="HIGH",
                impact="HIGH",
            )
        ],
    )

    matrix = risk_builder.build(outputs, _classification(), [])

    descriptions = [r.description for r in matrix]
    assert "Wireless audio dropout risk in RF-congested venue" in descriptions


def test_single_point_failure_risk_generates_technical_risk():
    """KAITO gate SINGLE_POINT_FAILURE_RISK=YES generates a HIGH TECHNICAL risk."""
    outputs = _empty_outputs()
    outputs["TECHNICAL"] = _domain_output(
        "TECHNICAL",
        gates={"SINGLE_POINT_FAILURE_RISK": "YES"},
    )

    matrix = risk_builder.build(outputs, _classification(), [])

    technical_risks = [r for r in matrix if r.risk_type == "TECHNICAL"]
    assert any("single point of failure" in r.description.lower() for r in technical_risks)
    spf_risk = next(r for r in technical_risks if "single point" in r.description.lower())
    assert spf_risk.likelihood == "HIGH"
    assert spf_risk.impact == "HIGH"


def test_margin_risk_high_generates_financial_risk():
    """AKIRA gate MARGIN_RISK_LEVEL=HIGH generates a HIGH FINANCIAL risk."""
    outputs = _empty_outputs()
    outputs["FINANCE"] = _domain_output(
        "FINANCE",
        gates={"MARGIN_RISK_LEVEL": "HIGH"},
    )

    matrix = risk_builder.build(outputs, _classification(), [])

    financial_risks = [r for r in matrix if r.risk_type == "FINANCIAL"]
    assert len(financial_risks) >= 1
    assert any(r.likelihood == "HIGH" for r in financial_risks)


def test_mega_complexity_generates_standing_risks():
    """MEGA complexity always adds both TECHNICAL and LOGISTICAL standing risks."""
    outputs = _empty_outputs()

    matrix = risk_builder.build(outputs, _classification(complexity="MEGA"), [])

    risk_types = [r.risk_type for r in matrix]
    assert "TECHNICAL" in risk_types
    assert "LOGISTICAL" in risk_types
    assert any("MEGA" in r.description for r in matrix)


def test_warning_resolution_generates_risk_entry():
    """A WARNING-severity TensionResolution maps to a risk entry."""
    outputs = _empty_outputs()
    resolutions = [
        TensionResolution(
            tension="CREATIVE>BUDGET",
            action="DOWNGRADE_CREATIVE_SCOPE",
            reason="Budget pressure HIGH",
            severity="WARNING",
        )
    ]

    matrix = risk_builder.build(outputs, _classification(budget_pressure="HIGH"), resolutions)

    # CREATIVE>BUDGET WARNING → FINANCIAL risk entry
    assert any(r.risk_type == "FINANCIAL" for r in matrix)


def test_empty_domain_outputs_returns_minimal():
    """With no tensions, no gates, and SIMPLE complexity, risk matrix is minimal."""
    outputs = _empty_outputs()

    matrix = risk_builder.build(outputs, _classification(complexity="SIMPLE"), [])

    # Should be empty or only contain explicitly flagged risks
    assert isinstance(matrix, list)
    # No standing risks for SIMPLE complexity
    assert not any("MEGA" in r.description for r in matrix)


def test_high_schedule_density_logistical_risk():
    """RYU structured_output schedule_density=HIGH generates a LOGISTICAL risk."""
    outputs = _empty_outputs()
    outputs["LOGISTICS"] = _domain_output(
        "LOGISTICS",
        structured_output={"schedule_density": "HIGH"},
    )

    matrix = risk_builder.build(outputs, _classification(), [])

    logistical_risks = [r for r in matrix if r.risk_type == "LOGISTICAL"]
    assert any("schedule density" in r.description.lower() for r in logistical_risks)


def test_declared_risks_deduplicated_by_description():
    """Two agents declaring the same risk description results in one entry."""
    shared_desc = "Location access may be restricted without permit"
    outputs = _empty_outputs()
    outputs["LOGISTICS"] = _domain_output(
        "LOGISTICS",
        declared_risks=[
            DeclaredRisk(type="LOGISTICAL", description=shared_desc, likelihood="MEDIUM", impact="MEDIUM"),
        ],
    )
    outputs["CREATIVE"] = _domain_output(
        "CREATIVE",
        declared_risks=[
            DeclaredRisk(type="LOGISTICAL", description=shared_desc, likelihood="LOW", impact="LOW"),
        ],
    )

    matrix = risk_builder.build(outputs, _classification(), [])

    matching = [r for r in matrix if r.description == shared_desc]
    assert len(matching) == 1

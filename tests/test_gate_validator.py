"""Unit tests for GateValidator domain enforcement."""

import pytest

from core.exceptions import GateViolationError
from core.gate_validator import GateValidator


class TestGateValidatorAKIRA:
    """Test AKIRA (Budget Gate) validation rules."""

    def test_valid_akira_response(self):
        """Valid AKIRA response should pass gate validation."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "AKIRA",
            "COST_STRUCTURE": "Labor: 60%, Equipment: 30%, Contingency: 10%",
            "MARGIN_RISK_LEVEL": "MEDIUM",
            "HIDDEN_COST_ALERT": "NONE",
        }

        validator.validate(response)

    def test_akira_missing_cost_structure(self):
        """AKIRA missing COST_STRUCTURE should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "AKIRA",
            "MARGIN_RISK_LEVEL": "LOW",
            "HIDDEN_COST_ALERT": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "COST_STRUCTURE" in exc_info.value.violations[0]

    def test_akira_invalid_margin_risk_level(self):
        """AKIRA with invalid MARGIN_RISK_LEVEL enum should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "AKIRA",
            "COST_STRUCTURE": "Labor: 50%",
            "MARGIN_RISK_LEVEL": "CRITICAL",
            "HIDDEN_COST_ALERT": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "MARGIN_RISK_LEVEL" in str(exc_info.value.violations)
        assert "must be LOW, MEDIUM, or HIGH" in str(exc_info.value.violations)

    def test_akira_multiple_violations(self):
        """AKIRA with multiple violations should report all."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "AKIRA",
            "MARGIN_RISK_LEVEL": "WRONG",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        violations = exc_info.value.violations
        assert len(violations) == 3
        assert any("COST_STRUCTURE" in v for v in violations)
        assert any("MARGIN_RISK_LEVEL" in v for v in violations)
        assert any("HIDDEN_COST_ALERT" in v for v in violations)


class TestGateValidatorRYU:
    """Test RYU (Logistics Gate) validation rules."""

    def test_valid_ryu_response(self):
        """Valid RYU response should pass gate validation."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-002",
            "AGENT_NAME": "RYU",
            "SCHEDULE_FEASIBILITY": "FEASIBLE",
            "CREW_LOAD_STATUS": "OPTIMAL",
            "DEPENDENCY_COLLISIONS": "NONE",
        }

        validator.validate(response)

    def test_ryu_invalid_schedule_feasibility(self):
        """RYU with invalid SCHEDULE_FEASIBILITY enum should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-002",
            "AGENT_NAME": "RYU",
            "SCHEDULE_FEASIBILITY": "TIGHT",
            "CREW_LOAD_STATUS": "OPTIMAL",
            "DEPENDENCY_COLLISIONS": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "SCHEDULE_FEASIBILITY" in str(exc_info.value.violations)
        assert "must be FEASIBLE, COMPRESSED, or UNREALISTIC" in str(
            exc_info.value.violations
        )

    def test_ryu_invalid_crew_load_status(self):
        """RYU with invalid CREW_LOAD_STATUS enum should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-002",
            "AGENT_NAME": "RYU",
            "SCHEDULE_FEASIBILITY": "COMPRESSED",
            "CREW_LOAD_STATUS": "CRITICAL",
            "DEPENDENCY_COLLISIONS": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "CREW_LOAD_STATUS" in str(exc_info.value.violations)
        assert "must be OPTIMAL, STRETCHED, or OVERLOADED" in str(
            exc_info.value.violations
        )


class TestGateValidatorKAITO:
    """Test KAITO (Technical Gate) validation rules."""

    def test_valid_kaito_response(self):
        """Valid KAITO response should pass gate validation."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-003",
            "AGENT_NAME": "KAITO",
            "INFRASTRUCTURE_COMPLEXITY": "MODERATE",
            "SINGLE_POINT_FAILURE_RISK": "NO",
            "COMPATIBILITY_WARNINGS": "NONE",
        }

        validator.validate(response)

    def test_kaito_invalid_infrastructure_complexity(self):
        """KAITO with invalid INFRASTRUCTURE_COMPLEXITY enum should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-003",
            "AGENT_NAME": "KAITO",
            "INFRASTRUCTURE_COMPLEXITY": "EXTREME",
            "SINGLE_POINT_FAILURE_RISK": "YES",
            "COMPATIBILITY_WARNINGS": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "INFRASTRUCTURE_COMPLEXITY" in str(exc_info.value.violations)
        assert "must be LOW, MODERATE, or HIGH" in str(exc_info.value.violations)

    def test_kaito_invalid_single_point_failure_risk(self):
        """KAITO with invalid SINGLE_POINT_FAILURE_RISK enum should fail."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-003",
            "AGENT_NAME": "KAITO",
            "INFRASTRUCTURE_COMPLEXITY": "HIGH",
            "SINGLE_POINT_FAILURE_RISK": "MAYBE",
            "COMPATIBILITY_WARNINGS": "NONE",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "SINGLE_POINT_FAILURE_RISK" in str(exc_info.value.violations)
        assert "must be YES or NO" in str(exc_info.value.violations)


class TestGateValidatorGeneral:
    """Test general GateValidator behavior."""

    def test_unknown_agent_fails(self):
        """Unknown agent should raise GateViolationError."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-999",
            "AGENT_NAME": "UNKNOWN_AGENT",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        assert "No gate validator registered" in exc_info.value.violations[0]

    def test_shogun_no_additional_gates(self):
        """SHOGUN has no additional gate requirements."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-004",
            "AGENT_NAME": "SHOGUN",
        }

        validator.validate(response)

    def test_hana_no_additional_gates(self):
        """HANA has no additional gate requirements."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-005",
            "AGENT_NAME": "HANA",
        }

        validator.validate(response)

    def test_aiko_no_additional_gates(self):
        """AIKO has no additional gate requirements."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-006",
            "AGENT_NAME": "AIKO",
        }

        validator.validate(response)

    def test_gate_violation_error_structure(self):
        """GateViolationError should have proper structure."""
        validator = GateValidator()

        response = {
            "MISSION_ID": "test-007",
            "AGENT_NAME": "AKIRA",
        }

        with pytest.raises(GateViolationError) as exc_info:
            validator.validate(response)

        error = exc_info.value
        assert error.agent_name == "AKIRA"
        assert error.mission_id == "test-007"
        assert isinstance(error.violations, list)
        assert len(error.violations) > 0

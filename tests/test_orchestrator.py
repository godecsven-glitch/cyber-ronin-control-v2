"""Unit tests for SHOGUN orchestrator."""

import os
from unittest.mock import MagicMock

import pytest

from core.exceptions import (
    AgentExecutionError,
    GateViolationError,
    LLMTransportError,
    SchemaValidationError,
)
from core.orchestrator import ShogunOrchestrator


@pytest.fixture(autouse=True)
def set_dummy_api_key(monkeypatch):
    """Set dummy API key for all tests."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-12345")


class TestShogunOrchestratorSuccess:
    """Test successful mission execution scenarios."""

    def test_all_agents_succeed_no_tension(self):
        """All agents succeed with no tension detected."""
        orchestrator = ShogunOrchestrator()

        mock_akira_response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "AKIRA",
            "CROSS_DOMAIN_TENSION": "NONE",
            "CONFIDENCE_SCORE": 0.9,
        }

        mock_ryu_response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "RYU",
            "CROSS_DOMAIN_TENSION": "NONE",
            "CONFIDENCE_SCORE": 0.85,
        }

        mock_kaito_response = {
            "MISSION_ID": "test-001",
            "AGENT_NAME": "KAITO",
            "CROSS_DOMAIN_TENSION": "NONE",
            "CONFIDENCE_SCORE": 0.88,
        }

        orchestrator.agents["AKIRA"].execute = MagicMock(return_value=mock_akira_response)
        orchestrator.agents["RYU"].execute = MagicMock(return_value=mock_ryu_response)
        orchestrator.agents["KAITO"].execute = MagicMock(return_value=mock_kaito_response)

        mission_payload = {
            "MISSION_ID": "test-001",
            "OBJECTIVE": "Test production",
            "CONTEXT": "Test context",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "SUCCESS"
        assert result["MISSION_ID"] == "test-001"
        assert "AKIRA" in result["AGENT_RESULTS"]
        assert "RYU" in result["AGENT_RESULTS"]
        assert "KAITO" in result["AGENT_RESULTS"]
        assert result["TENSION_DETECTED"] is False
        assert result["TENSION_FLAGS"] == []

    def test_tension_markers_aggregated(self):
        """Tension markers from multiple agents are aggregated."""
        orchestrator = ShogunOrchestrator()

        orchestrator.agents["AKIRA"].execute = MagicMock(
            return_value={
                "MISSION_ID": "test-002",
                "AGENT_NAME": "AKIRA",
                "CROSS_DOMAIN_TENSION": "[BUDGET>CREATIVE]\n[BUDGET>TECH]",
            }
        )

        orchestrator.agents["RYU"].execute = MagicMock(
            return_value={
                "MISSION_ID": "test-002",
                "AGENT_NAME": "RYU",
                "CROSS_DOMAIN_TENSION": "[LOGISTICS>BUDGET]",
            }
        )

        orchestrator.agents["KAITO"].execute = MagicMock(
            return_value={
                "MISSION_ID": "test-002",
                "AGENT_NAME": "KAITO",
                "CROSS_DOMAIN_TENSION": "NONE",
            }
        )

        mission_payload = {
            "MISSION_ID": "test-002",
            "OBJECTIVE": "Complex production",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "SUCCESS"
        assert result["TENSION_DETECTED"] is True
        assert len(result["TENSION_FLAGS"]) == 3
        assert "[BUDGET>CREATIVE]" in result["TENSION_FLAGS"]
        assert "[BUDGET>TECH]" in result["TENSION_FLAGS"]
        assert "[LOGISTICS>BUDGET]" in result["TENSION_FLAGS"]


class TestShogunOrchestratorFailures:
    """Test failure handling scenarios."""

    def test_akira_fails_early(self):
        """AKIRA failure stops execution before RYU/KAITO."""
        orchestrator = ShogunOrchestrator()

        orchestrator.agents["AKIRA"].execute = MagicMock(
            side_effect=GateViolationError(
                agent_name="AKIRA",
                mission_id="test-003",
                violations=["Missing COST_STRUCTURE"],
            )
        )

        ryu_mock = MagicMock()
        kaito_mock = MagicMock()
        orchestrator.agents["RYU"].execute = ryu_mock
        orchestrator.agents["KAITO"].execute = kaito_mock

        mission_payload = {
            "MISSION_ID": "test-003",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "FAILED"
        assert result["FAILED_AGENT"] == "AKIRA"
        assert result["ERROR_TYPE"] == "GATE_VIOLATION_ERROR"
        assert "violations" in result["ERROR_DETAILS"]

        ryu_mock.assert_not_called()
        kaito_mock.assert_not_called()

    def test_ryu_fails_after_akira_success(self):
        """RYU failure returns partial results from AKIRA."""
        orchestrator = ShogunOrchestrator()

        akira_response = {
            "MISSION_ID": "test-004",
            "AGENT_NAME": "AKIRA",
            "CROSS_DOMAIN_TENSION": "NONE",
        }

        orchestrator.agents["AKIRA"].execute = MagicMock(return_value=akira_response)

        orchestrator.agents["RYU"].execute = MagicMock(
            side_effect=SchemaValidationError(
                message="Missing SCHEDULE_FEASIBILITY",
                missing_fields=["SCHEDULE_FEASIBILITY"],
            )
        )

        kaito_mock = MagicMock()
        orchestrator.agents["KAITO"].execute = kaito_mock

        mission_payload = {
            "MISSION_ID": "test-004",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "FAILED"
        assert result["FAILED_AGENT"] == "RYU"
        assert result["ERROR_TYPE"] == "SCHEMA_VALIDATION_ERROR"
        assert "AKIRA" in result["PARTIAL_RESULTS"]
        assert "RYU" not in result["PARTIAL_RESULTS"]
        assert "KAITO" not in result["PARTIAL_RESULTS"]

        kaito_mock.assert_not_called()

    def test_llm_transport_error_handled(self):
        """LLM transport error produces structured failure report."""
        orchestrator = ShogunOrchestrator()

        orchestrator.agents["AKIRA"].execute = MagicMock(
            side_effect=LLMTransportError(
                message="API timeout",
                status_code=504,
                retry_count=3,
            )
        )

        mission_payload = {
            "MISSION_ID": "test-005",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "FAILED"
        assert result["FAILED_AGENT"] == "AKIRA"
        assert result["ERROR_TYPE"] == "LLM_TRANSPORT_ERROR"
        assert result["ERROR_DETAILS"]["status_code"] == 504
        assert result["ERROR_DETAILS"]["retry_count"] == 3

    def test_agent_execution_error_handled(self):
        """Generic agent execution error produces structured report."""
        orchestrator = ShogunOrchestrator()

        orchestrator.agents["AKIRA"].execute = MagicMock(
            side_effect=AgentExecutionError(
                message="Agent execution failed",
                agent_name="AKIRA",
                mission_id="test-006",
            )
        )

        mission_payload = {
            "MISSION_ID": "test-006",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "FAILED"
        assert result["FAILED_AGENT"] == "AKIRA"
        assert result["ERROR_TYPE"] == "AGENT_EXECUTION_ERROR"

    def test_unexpected_error_handled(self):
        """Unexpected exceptions are caught and reported."""
        orchestrator = ShogunOrchestrator()

        orchestrator.agents["AKIRA"].execute = MagicMock(
            side_effect=RuntimeError("Unexpected error")
        )

        mission_payload = {
            "MISSION_ID": "test-007",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        result = orchestrator.execute_mission(mission_payload)

        assert result["STATUS"] == "FAILED"
        assert result["FAILED_AGENT"] == "AKIRA"
        assert result["ERROR_TYPE"] == "UNEXPECTED_ERROR"
        assert "Unexpected error" in result["ERROR_MESSAGE"]


class TestShogunOrchestratorDispatch:
    """Test dispatch payload construction."""

    def test_dispatch_payload_structure(self):
        """Dispatch payloads have correct structure."""
        orchestrator = ShogunOrchestrator()

        captured_dispatch = None

        def capture_dispatch(payload):
            nonlocal captured_dispatch
            captured_dispatch = payload
            return {
                "MISSION_ID": "test-008",
                "AGENT_NAME": "AKIRA",
                "CROSS_DOMAIN_TENSION": "NONE",
            }

        orchestrator.agents["AKIRA"].execute = capture_dispatch
        orchestrator.agents["RYU"].execute = MagicMock(
            side_effect=SchemaValidationError("Stop after AKIRA")
        )

        mission_payload = {
            "MISSION_ID": "test-008",
            "OBJECTIVE": "Production objective",
            "CONTEXT": "Mission context",
            "CONSTRAINTS": {"budget": 50000},
        }

        orchestrator.execute_mission(mission_payload)

        assert captured_dispatch is not None
        assert captured_dispatch["MISSION_ID"] == "test-008"
        assert captured_dispatch["MISSION_CONTEXT"] == "Mission context"
        assert "DOMAIN_OBJECTIVE" in captured_dispatch
        assert captured_dispatch["INPUTS"]["objective"] == "Production objective"
        assert captured_dispatch["CONSTRAINTS"]["budget"] == 50000

    def test_prior_results_passed_sequentially(self):
        """Each agent receives prior agent results in INPUTS."""
        orchestrator = ShogunOrchestrator()

        ryu_dispatch = None

        def capture_ryu_dispatch(payload):
            nonlocal ryu_dispatch
            ryu_dispatch = payload
            return {
                "MISSION_ID": "test-009",
                "AGENT_NAME": "RYU",
                "CROSS_DOMAIN_TENSION": "NONE",
            }

        akira_response = {
            "MISSION_ID": "test-009",
            "AGENT_NAME": "AKIRA",
            "MARGIN_RISK_LEVEL": "MEDIUM",
        }

        orchestrator.agents["AKIRA"].execute = MagicMock(return_value=akira_response)
        orchestrator.agents["RYU"].execute = capture_ryu_dispatch
        orchestrator.agents["KAITO"].execute = MagicMock(
            side_effect=SchemaValidationError("Stop after RYU")
        )

        mission_payload = {
            "MISSION_ID": "test-009",
            "OBJECTIVE": "Test",
            "CONTEXT": "Test",
            "CONSTRAINTS": {},
        }

        orchestrator.execute_mission(mission_payload)

        assert ryu_dispatch is not None
        assert "AKIRA" in ryu_dispatch["INPUTS"]["prior_agent_outputs"]
        assert (
            ryu_dispatch["INPUTS"]["prior_agent_outputs"]["AKIRA"]["MARGIN_RISK_LEVEL"]
            == "MEDIUM"
        )

"""Tests for /missions API endpoint."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from api.main import app
from services.mission_repository import InMemoryMissionRepository

client = TestClient(app)


@pytest.fixture(autouse=True)
def dev_mode_bypass(monkeypatch):
    """Run missions tests without API key (dev bypass).

    These tests focus on mission orchestration logic, not auth.
    Removing the API key activates the dev bypass in require_api_key().
    """
    from core.config import initialize_config, reset_config
    monkeypatch.delenv("CYBER_RONIN_API_KEY", raising=False)
    reset_config()
    initialize_config()


class TestMissionsEndpointSuccess:
    """Test successful mission execution scenarios."""

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_mission_success_no_tension(self, mock_orchestrator_class):
        """Valid mission request returns SUCCESS with agent results."""
        # Mock orchestrator to return success
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "TEST-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {
                "AKIRA": {"MARGIN_RISK_LEVEL": "LOW"},
                "RYU": {"SCHEDULE_FEASIBILITY": "FEASIBLE"},
                "KAITO": {"INFRASTRUCTURE_COMPLEXITY": "LOW"},
            },
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-001",
                "objective": "Plan documentary shoot in Tokyo",
                "context": "5-day shoot with local crew",
                "constraints": {"budget": "$50k", "timeline": "3 weeks"},
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["mission_id"] == "TEST-001"
        assert data["status"] == "SUCCESS"
        assert data["agent_results"] is not None
        assert data["tension_detected"] is False
        assert data["tension_flags"] == []
        assert data["failed_agent"] is None
        assert data["error_type"] is None

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_mission_success_with_tension(self, mock_orchestrator_class):
        """Mission succeeds but detects cross-domain tension."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "TEST-002",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {
                "AKIRA": {"MARGIN_RISK_LEVEL": "HIGH"},
                "RYU": {"SCHEDULE_FEASIBILITY": "COMPRESSED"},
                "KAITO": {"INFRASTRUCTURE_COMPLEXITY": "MODERATE"},
            },
            "TENSION_DETECTED": True,
            "TENSION_FLAGS": ["[BUDGET>LOGISTICS]", "[LOGISTICS>TECHNICAL]"],
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-002",
                "objective": "Emergency reshoot with tight budget",
                "context": "Client demands 4K but budget reduced",
                "constraints": {},
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "SUCCESS"
        assert data["tension_detected"] is True
        assert len(data["tension_flags"]) == 2
        assert "[BUDGET>LOGISTICS]" in data["tension_flags"]


class TestMissionsEndpointFailure:
    """Test mission failure scenarios (business failures, not system errors)."""

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_mission_failed_agent_execution_error(self, mock_orchestrator_class):
        """Agent execution failure returns FAILED with error details."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "TEST-003",
            "STATUS": "FAILED",
            "FAILED_AGENT": "AKIRA",
            "ERROR_TYPE": "AGENT_EXECUTION_ERROR",
            "ERROR_MESSAGE": "Agent execution failed: Budget analysis incomplete",
            "PARTIAL_RESULTS": {},
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-003",
                "objective": "Analyze production budget",
                "context": "Complex multi-location shoot",
                "constraints": {},
            },
        )

        assert response.status_code == 200  # Business failure, not HTTP error
        data = response.json()
        assert data["status"] == "FAILED"
        assert data["failed_agent"] == "AKIRA"
        assert data["error_type"] == "AGENT_EXECUTION_ERROR"
        assert data["error_message"] is not None
        assert data["agent_results"] is None

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_mission_failed_with_partial_results(self, mock_orchestrator_class):
        """RYU fails after AKIRA succeeds, partial results included."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "TEST-004",
            "STATUS": "FAILED",
            "FAILED_AGENT": "RYU",
            "ERROR_TYPE": "GATE_VIOLATION_ERROR",
            "ERROR_MESSAGE": "Gate validation failed for agent 'RYU'",
            "PARTIAL_RESULTS": {
                "AKIRA": {"MARGIN_RISK_LEVEL": "MEDIUM"},
            },
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-004",
                "objective": "Plan shoot with strict timeline",
                "context": "Client deadline is non-negotiable",
                "constraints": {"max_days": 5},
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "FAILED"
        assert data["failed_agent"] == "RYU"
        assert data["partial_results"] is not None
        assert "AKIRA" in data["partial_results"]


class TestMissionsEndpointValidation:
    """Test request validation (Pydantic schema enforcement)."""

    def test_missing_required_field_returns_422(self):
        """Missing mission_id triggers Pydantic validation error."""
        response = client.post(
            "/missions/",
            json={
                # missing mission_id
                "objective": "Some objective",
                "context": "Some context",
            },
        )

        assert response.status_code == 422
        error = response.json()
        assert "detail" in error

    def test_empty_mission_id_returns_422(self):
        """Empty mission_id violates min_length constraint."""
        response = client.post(
            "/missions/",
            json={
                "mission_id": "",  # Empty string
                "objective": "Some objective",
                "context": "Some context",
            },
        )

        assert response.status_code == 422

    def test_extra_fields_rejected(self):
        """Extra fields trigger Pydantic 'forbid' validation."""
        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-005",
                "objective": "Valid objective",
                "context": "Valid context",
                "constraints": {},
                "extra_field": "This should be rejected",
            },
        )

        assert response.status_code == 422

    def test_invalid_json_returns_422(self):
        """Malformed JSON triggers FastAPI validation."""
        response = client.post(
            "/missions/",
            data="not valid json",
            headers={"Content-Type": "application/json"},
        )

        assert response.status_code == 422


class TestMissionsEndpointSystemErrors:
    """Test unexpected system errors (should be rare)."""

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_unexpected_exception_returns_500(self, mock_orchestrator_class):
        """Unexpected exception triggers HTTP 500."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.side_effect = RuntimeError(
            "Unexpected system failure"
        )

        response = client.post(
            "/missions/",
            json={
                "mission_id": "TEST-006",
                "objective": "Some objective",
                "context": "Some context",
                "constraints": {},
            },
        )

        assert response.status_code == 500
        error = response.json()
        assert "detail" in error
        assert "Internal server error" in error["detail"]


class TestMissionsPersistence:
    """Test mission persistence (Phase 5)."""

    @patch("api.routes.missions.ShogunOrchestrator")
    @patch("api.routes.missions.get_mission_repository")
    def test_mission_saved_and_retrievable(
        self, mock_get_repo, mock_orchestrator_class
    ):
        """POST /missions saves mission, GET retrieves it."""
        # Setup fresh repository
        repo = InMemoryMissionRepository()
        repo.clear()
        mock_get_repo.return_value = repo

        # Mock orchestrator
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "PERSIST-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {"AKIRA": {"test": "result"}},
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        # Execute mission
        post_response = client.post(
            "/missions/",
            json={
                "mission_id": "PERSIST-001",
                "objective": "Test persistence",
                "context": "Verify storage works",
                "constraints": {"test": True},
            },
        )
        assert post_response.status_code == 200

        # Retrieve mission
        get_response = client.get("/missions/PERSIST-001")
        assert get_response.status_code == 200

        data = get_response.json()
        assert data["mission_id"] == "PERSIST-001"
        assert "request" in data
        assert "result" in data
        assert data["request"]["MISSION_ID"] == "PERSIST-001"
        assert data["result"]["STATUS"] == "SUCCESS"

    @patch("api.routes.missions.get_mission_repository")
    def test_get_missing_mission_returns_404(self, mock_get_repo):
        """GET /missions/{id} returns 404 for non-existent mission."""
        repo = InMemoryMissionRepository()
        repo.clear()
        mock_get_repo.return_value = repo

        response = client.get("/missions/NONEXISTENT-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestHealthEndpoint:
    """Test /health endpoint."""

    def test_health_check_returns_200(self):
        """Health endpoint returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "cyber-ronin-control"

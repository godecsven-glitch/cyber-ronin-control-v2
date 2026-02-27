"""Tests for API Key authentication middleware."""

import os
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Must set environment before importing app
os.environ.setdefault("ENVIRONMENT", "development")

from api.main import app  # noqa: E402
from api.middleware.auth import API_KEY_HEADER
from core.config import API_KEY_ENV_VAR

client = TestClient(app)

TEST_API_KEY = "test-secret-key-12345"


class TestAuthMiddleware:
    """Test API key authentication on protected endpoints."""

    @pytest.fixture(autouse=True)
    def set_api_key_env(self, monkeypatch):
        """Set API key, reload config, and mock DB for auth tests.

        The DB mock makes path-3 (unknown key → DB lookup) return None,
        so invalid-key tests get 403 instead of a DB connection error.
        """
        from core.config import initialize_config, reset_config
        from database.base import get_db
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()

        # Override DB dependency: unknown keys return "not found" cleanly
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        def _mock_get_db():
            yield mock_db
        app.dependency_overrides[get_db] = _mock_get_db
        yield
        app.dependency_overrides.pop(get_db, None)

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_post_mission_with_valid_key_returns_200(self, mock_orchestrator_class):
        """Valid API key allows mission execution."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "AUTH-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {},
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "AUTH-001",
                "objective": "Test auth",
                "context": "Valid key test",
                "constraints": {},
            },
            headers={API_KEY_HEADER: TEST_API_KEY},
        )

        assert response.status_code == 200

    def test_post_mission_missing_key_returns_401(self):
        """Missing API key returns 401 Unauthorized."""
        response = client.post(
            "/missions/",
            json={
                "mission_id": "AUTH-002",
                "objective": "Test auth",
                "context": "Missing key test",
                "constraints": {},
            },
            # No API key header
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "Authentication required" in data["detail"]

    def test_post_mission_invalid_key_returns_403(self):
        """Invalid API key returns 403 Forbidden."""
        response = client.post(
            "/missions/",
            json={
                "mission_id": "AUTH-003",
                "objective": "Test auth",
                "context": "Invalid key test",
                "constraints": {},
            },
            headers={API_KEY_HEADER: "wrong-key-12345"},
        )

        assert response.status_code == 403
        data = response.json()
        assert "detail" in data
        assert "Invalid API key" in data["detail"]

    def test_get_mission_with_valid_key_returns_200(self):
        """Valid API key allows mission retrieval."""
        # First create a mission
        with patch("api.routes.missions.ShogunOrchestrator") as mock_class:
            mock = MagicMock()
            mock_class.return_value = mock
            mock.execute_mission.return_value = {
                "MISSION_ID": "AUTH-004",
                "STATUS": "SUCCESS",
                "AGENT_RESULTS": {},
                "TENSION_DETECTED": False,
                "TENSION_FLAGS": [],
            }

            client.post(
                "/missions/",
                json={
                    "mission_id": "AUTH-004",
                    "objective": "Test retrieval",
                    "context": "Valid key",
                    "constraints": {},
                },
                headers={API_KEY_HEADER: TEST_API_KEY},
            )

        # Now retrieve it
        response = client.get(
            "/missions/AUTH-004",
            headers={API_KEY_HEADER: TEST_API_KEY},
        )

        assert response.status_code == 200

    def test_get_mission_missing_key_returns_401(self):
        """Missing API key on GET returns 401."""
        response = client.get("/missions/ANY-ID")

        assert response.status_code == 401

    def test_get_mission_invalid_key_returns_403(self):
        """Invalid API key on GET returns 403."""
        response = client.get(
            "/missions/ANY-ID",
            headers={API_KEY_HEADER: "wrong-key"},
        )

        assert response.status_code == 403


class TestHealthEndpointAuthBypass:
    """Test that health endpoint bypasses authentication."""

    def test_health_no_key_returns_200(self):
        """Health check works without API key."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_with_key_returns_200(self):
        """Health check also works with API key (doesn't break)."""
        with patch.dict("os.environ", {API_KEY_ENV_VAR: TEST_API_KEY}):
            response = client.get(
                "/health",
                headers={API_KEY_HEADER: TEST_API_KEY},
            )

            assert response.status_code == 200


class TestAuthSecurity:
    """Security-focused auth tests."""

    @pytest.fixture(autouse=True)
    def set_api_key_env(self, monkeypatch):
        """Set API key, reload config, and mock DB for security tests."""
        from core.config import initialize_config, reset_config
        from database.base import get_db
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()

        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        def _mock_get_db():
            yield mock_db
        app.dependency_overrides[get_db] = _mock_get_db
        yield
        app.dependency_overrides.pop(get_db, None)

    def test_error_message_does_not_expose_expected_key(self):
        """Error messages never reveal what the correct key is."""
        response = client.post(
            "/missions/",
            json={"mission_id": "SEC-001", "objective": "Test", "context": "Test"},
            headers={API_KEY_HEADER: "wrong-key"},
        )

        assert response.status_code == 403
        response_text = response.text.lower()

        # Should not contain any part of the expected key
        assert TEST_API_KEY not in response.text
        assert "test-secret" not in response_text
        assert "12345" not in response_text

    def test_www_authenticate_header_on_401(self):
        """401 responses include WWW-Authenticate header."""
        response = client.post(
            "/missions/",
            json={"mission_id": "SEC-002", "objective": "Test", "context": "Test"},
        )

        assert response.status_code == 401
        assert "www-authenticate" in response.headers
        assert "ApiKey" in response.headers["www-authenticate"]


class TestAuthDevMode:
    """Test authentication behavior when key is not configured (development)."""

    def test_no_env_key_allows_requests(self, monkeypatch):
        """When CYBER_RONIN_API_KEY is not set, auth is bypassed (dev mode)."""
        from core.config import initialize_config, reset_config
        # Clear the env var and reload config so dev bypass is active
        monkeypatch.delenv(API_KEY_ENV_VAR, raising=False)
        reset_config()
        initialize_config()

        with patch("api.routes.missions.ShogunOrchestrator") as mock_class:
            mock = MagicMock()
            mock_class.return_value = mock
            mock.execute_mission.return_value = {
                "MISSION_ID": "DEV-001",
                "STATUS": "SUCCESS",
                "AGENT_RESULTS": {},
                "TENSION_DETECTED": False,
                "TENSION_FLAGS": [],
            }

            # Should work without API key in dev mode
            response = client.post(
                "/missions/",
                json={
                    "mission_id": "DEV-001",
                    "objective": "Dev mode test",
                    "context": "No auth configured",
                    "constraints": {},
                },
            )

            assert response.status_code == 200

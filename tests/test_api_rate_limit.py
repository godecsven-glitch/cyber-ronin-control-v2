"""Tests for rate limiting middleware."""

import os
import time
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Must set environment before importing app
os.environ.setdefault("ENVIRONMENT", "development")

from api.main import app  # noqa: E402
from api.middleware.auth import API_KEY_HEADER
from core.config import API_KEY_ENV_VAR
from api.middleware.rate_limit import RateLimiter

client = TestClient(app)

TEST_API_KEY = "test-rate-limit-key"


class TestRateLimitBasic:
    """Basic rate limiting functionality."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up API key and clear rate limit state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_under_limit_returns_200(self, mock_orchestrator_class):
        """Requests under limit succeed."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "RL-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {},
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "RL-001",
                "objective": "Test rate limit",
                "context": "Under limit",
                "constraints": {},
            },
            headers={API_KEY_HEADER: TEST_API_KEY},
        )

        assert response.status_code == 200

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_rate_limit_headers_present(self, mock_orchestrator_class):
        """Response includes X-RateLimit-* headers."""
        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "RL-002",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {},
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        response = client.post(
            "/missions/",
            json={
                "mission_id": "RL-002",
                "objective": "Test headers",
                "context": "Check headers",
                "constraints": {},
            },
            headers={API_KEY_HEADER: TEST_API_KEY},
        )

        assert response.status_code == 200
        assert "X-RateLimit-Limit" in response.headers
        assert "X-RateLimit-Remaining" in response.headers
        assert "X-RateLimit-Reset" in response.headers

        limit = int(response.headers["X-RateLimit-Limit"])
        remaining = int(response.headers["X-RateLimit-Remaining"])

        assert limit == 60  # Default
        assert 0 <= remaining < 60  # Should be decrementing, exact value depends on test order


class TestRateLimitExceeding:
    """Rate limit enforcement when limit exceeded."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up API key and clear rate limit state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    def test_over_limit_returns_429(self):
        """Requests over limit return 429 Too Many Requests."""
        # Create a limiter with very low limit for testing
        limiter = RateLimiter()
        limiter.config.requests_per_window = 3
        limiter.config.window_seconds = 60

        # Make 3 allowed requests
        for i in range(3):
            allowed, _ = limiter.is_allowed("test-key-429")
            assert allowed, f"Request {i+1} should be allowed"

        # 4th request should be rejected
        allowed, headers = limiter.is_allowed("test-key-429")
        assert not allowed
        assert headers["X-RateLimit-Remaining"] == 0

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_api_returns_429_when_limited(self, mock_orchestrator_class):
        """API returns 429 with proper headers when rate limited."""
        # Create a custom rate limit config with low limit
        from api.middleware.rate_limit import RateLimitConfig

        with patch("api.routes.missions._get_rate_limit_config", return_value=RateLimitConfig(requests_per_window=2, window_seconds=60)):
            mock_orchestrator = MagicMock()
            mock_orchestrator_class.return_value = mock_orchestrator
            mock_orchestrator.execute_mission.return_value = {
                "MISSION_ID": "RL-429",
                "STATUS": "SUCCESS",
                "AGENT_RESULTS": {},
                "TENSION_DETECTED": False,
                "TENSION_FLAGS": [],
            }

            # Use 2 requests
            for i in range(2):
                response = client.post(
                    "/missions/",
                    json={
                        "mission_id": f"RL-429-{i}",
                        "objective": "Test 429",
                        "context": "Test",
                        "constraints": {},
                    },
                    headers={API_KEY_HEADER: TEST_API_KEY},
                )
                assert response.status_code == 200

            # 3rd request should be rate limited
            response = client.post(
                "/missions/",
                json={
                    "mission_id": "RL-429-3",
                    "objective": "Test 429",
                    "context": "Should be limited",
                    "constraints": {},
                },
                headers={API_KEY_HEADER: TEST_API_KEY},
            )

            assert response.status_code == 429
            assert "detail" in response.json()
            assert "Rate limit exceeded" in response.json()["detail"]
            assert "Retry-After" in response.headers
            assert "X-RateLimit-Limit" in response.headers


class TestRateLimitKeyIsolation:
    """Rate limits are isolated per API key."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up and clear rate limit state."""
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    def test_different_keys_have_separate_limits(self):
        """Rate limit counters are per-API-key."""
        limiter = RateLimiter()
        limiter.config.requests_per_window = 5
        limiter.config.window_seconds = 60

        key_a = "key-a"
        key_b = "key-b"

        # Use up key_a's limit
        for _ in range(5):
            allowed, _ = limiter.is_allowed(key_a)
            assert allowed

        # key_a should be limited
        allowed, _ = limiter.is_allowed(key_a)
        assert not allowed

        # key_b should still be allowed
        allowed, _ = limiter.is_allowed(key_b)
        assert allowed


class TestRateLimitWindowReset:
    """Rate limit window resets correctly."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up and clear rate limit state."""
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    def test_window_expires_old_requests(self):
        """Old requests outside window are forgotten."""
        limiter = RateLimiter()
        limiter.config.requests_per_window = 2
        limiter.config.window_seconds = 10  # 10 second window for testing

        key = "window-test-key"

        # Make requests at specific times
        with patch("api.middleware.rate_limit.time.monotonic") as mock_time:
            # t=0: 2 requests
            mock_time.return_value = 0
            assert limiter.is_allowed(key)[0]
            assert limiter.is_allowed(key)[0]

            # t=0: 3rd request should be rejected
            allowed, _ = limiter.is_allowed(key)
            assert not allowed

            # t=11: window has passed, should be allowed again
            mock_time.return_value = 11
            allowed, _ = limiter.is_allowed(key)
            assert allowed


class TestRateLimitHeaders:
    """Rate limit header accuracy."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up and clear rate limit state."""
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    def test_remaining_decrements_correctly(self):
        """X-RateLimit-Remaining decreases with each request."""
        limiter = RateLimiter()
        limiter.config.requests_per_window = 5
        limiter.config.window_seconds = 60

        key = "header-test-key"

        for i in range(5):
            allowed, headers = limiter.is_allowed(key)
            assert allowed
            assert headers["X-RateLimit-Remaining"] == 4 - i


class TestRateLimitDevMode:
    """Rate limiting behavior in dev mode (no API key configured)."""

    def test_no_api_key_bypasses_rate_limit(self, monkeypatch):
        """When no API key env var, rate limiting is bypassed."""
        from core.config import initialize_config, reset_config
        # Clear env var and reload config so dev bypass is active
        monkeypatch.delenv(API_KEY_ENV_VAR, raising=False)
        reset_config()
        initialize_config()
        RateLimiter().clear_all()

        with patch("api.routes.missions.ShogunOrchestrator") as mock_class:
            mock = MagicMock()
            mock_class.return_value = mock
            mock.execute_mission.return_value = {
                "MISSION_ID": "DEV-RL",
                "STATUS": "SUCCESS",
                "AGENT_RESULTS": {},
                "TENSION_DETECTED": False,
                "TENSION_FLAGS": [],
            }

            # Request without API key header
            response = client.post(
                "/missions/",
                json={
                    "mission_id": "DEV-RL",
                    "objective": "Dev mode",
                    "context": "No key",
                    "constraints": {},
                },
            )

            assert response.status_code == 200


class TestRateLimitNoOrchestratorCall:
    """Rate limiting prevents orchestrator execution when limited."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up API key and clear rate limit state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    @patch("api.routes.missions.ShogunOrchestrator")
    def test_rate_limited_no_orchestrator_call(self, mock_orchestrator_class):
        """When rate limited, orchestrator is never called."""
        from api.middleware.rate_limit import RateLimitConfig

        with patch("api.routes.missions._get_rate_limit_config", return_value=RateLimitConfig(requests_per_window=1, window_seconds=60)):
            mock_orchestrator = MagicMock()
            mock_orchestrator_class.return_value = mock_orchestrator
            mock_orchestrator.execute_mission.return_value = {
                "MISSION_ID": "RL-NO-ORCH",
                "STATUS": "SUCCESS",
                "AGENT_RESULTS": {},
                "TENSION_DETECTED": False,
                "TENSION_FLAGS": [],
            }

            # First request - orchestrator called
            response = client.post(
                "/missions/",
                json={
                    "mission_id": "RL-NO-ORCH-1",
                    "objective": "First",
                    "context": "Test",
                    "constraints": {},
                },
                headers={API_KEY_HEADER: TEST_API_KEY},
            )
            assert response.status_code == 200
            assert mock_orchestrator.execute_mission.call_count == 1

            # Second request - rate limited, orchestrator not called again
            response = client.post(
                "/missions/",
                json={
                    "mission_id": "RL-NO-ORCH-2",
                    "objective": "Second",
                    "context": "Should be limited",
                    "constraints": {},
                },
                headers={API_KEY_HEADER: TEST_API_KEY},
            )
            assert response.status_code == 429
            # Orchestrator call count should still be 1
            assert mock_orchestrator.execute_mission.call_count == 1


class TestRateLimitAppliesToBothEndpoints:
    """Rate limiting applies to both POST and GET endpoints."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up API key and clear rate limit state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv(API_KEY_ENV_VAR, TEST_API_KEY)
        reset_config()
        initialize_config()
        RateLimiter().clear_all()
        yield
        RateLimiter().clear_all()

    def test_get_endpoint_rate_limited(self):
        """GET /missions/{id} is also rate limited."""
        from api.middleware.rate_limit import RateLimitConfig

        # Clear rate limit state for the test key
        RateLimiter().clear_key(TEST_API_KEY)

        with patch("api.routes.missions._get_rate_limit_config", return_value=RateLimitConfig(requests_per_window=3, window_seconds=60)):
            # Create a mission first (uses 1 request)
            with patch("api.routes.missions.ShogunOrchestrator") as mock_class:
                mock = MagicMock()
                mock_class.return_value = mock
                mock.execute_mission.return_value = {
                    "MISSION_ID": "RL-GET-TEST",
                    "STATUS": "SUCCESS",
                    "AGENT_RESULTS": {},
                    "TENSION_DETECTED": False,
                    "TENSION_FLAGS": [],
                }

                client.post(
                    "/missions/",
                    json={
                        "mission_id": "RL-GET-TEST",
                        "objective": "Create",
                        "context": "Test",
                        "constraints": {},
                    },
                    headers={API_KEY_HEADER: TEST_API_KEY},
                )

            # Use up remaining limit with GET requests
            # First GET (2nd request)
            response = client.get(
                "/missions/RL-GET-TEST",
                headers={API_KEY_HEADER: TEST_API_KEY},
            )
            assert response.status_code == 200

            # Second GET (3rd request) - should work
            response = client.get(
                "/missions/RL-GET-TEST",
                headers={API_KEY_HEADER: TEST_API_KEY},
            )
            assert response.status_code == 200

            # Third GET (4th request) - should be rate limited
            response = client.get(
                "/missions/RL-GET-TEST",
                headers={API_KEY_HEADER: TEST_API_KEY},
            )
            assert response.status_code == 429

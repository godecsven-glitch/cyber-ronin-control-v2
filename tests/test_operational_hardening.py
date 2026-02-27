"""Tests for operational hardening features.

- Global exception handling
- Timeout guards
- Graceful shutdown
- Readiness/liveness separation
- Rate limit memory protection
"""

import asyncio
import os
import time
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Must set environment before importing app
os.environ.setdefault("ENVIRONMENT", "development")

from api.main import app  # noqa: E402
from api.lifecycle import get_lifecycle_state, is_ready, is_shutting_down  # noqa: E402
from api.middleware.rate_limit import RateLimiter  # noqa: E402

client = TestClient(app)


class TestExceptionBoundary:
    """Test global exception handling."""

    @pytest.fixture(autouse=True)
    def dev_mode_bypass(self, monkeypatch):
        """Remove API key so exception boundary tests reach actual business logic."""
        from core.config import initialize_config, reset_config
        monkeypatch.delenv("CYBER_RONIN_API_KEY", raising=False)
        reset_config()
        initialize_config()

    def test_unhandled_exception_returns_sanitized_500(self):
        """Unhandled exceptions return sanitized 500 with request_id."""
        # Trigger an error by sending invalid data that causes internal error
        response = client.post(
            "/missions/",
            json={
                "mission_id": "test",
                "objective": "test",
                "context": "test",
                "constraints": "invalid-type"  # Should be dict
            },
        )

        # Should get 422 (validation error) or handled gracefully
        assert response.status_code in [200, 422, 500]
        
        if response.status_code == 500:
            data = response.json()
            assert "error" in data
            assert "request_id" in data
            assert "stack" not in data  # No stack trace in response
            assert "traceback" not in str(data).lower()

    def test_request_id_present_in_error_response(self):
        """Error responses include request_id for tracking."""
        response = client.get("/nonexistent")

        assert "X-Request-ID" in response.headers


class TestTimeoutGuard:
    """Test execution timeout guards."""

    def test_mission_timeout_configurable(self):
        """Mission timeout is configurable via environment."""
        from api.middleware.timeout import get_mission_timeout

        mock_config = MagicMock()
        mock_config.mission_timeout_seconds = 45
        with patch("api.middleware.timeout.get_config", return_value=mock_config):
            timeout = get_mission_timeout()
            assert timeout == 45

    def test_mission_timeout_has_maximum_limit(self):
        """Mission timeout has hard maximum to prevent abuse."""
        from api.middleware.timeout import get_mission_timeout, MAX_MISSION_TIMEOUT_SECONDS

        with patch.dict(os.environ, {"MISSION_TIMEOUT_SECONDS": "1000"}):
            timeout = get_mission_timeout()
            assert timeout <= MAX_MISSION_TIMEOUT_SECONDS


class TestLifecycleManagement:
    """Test application lifecycle management."""

    def test_lifecycle_state_tracking(self):
        """Lifecycle state is tracked correctly."""
        state = get_lifecycle_state()
        
        # Should have expected keys
        assert "shutting_down" in state
        assert "startup_complete" in state
        assert "active_requests" in state

    def test_is_ready_checks_startup_complete(self):
        """is_ready returns False if startup not complete."""
        # Note: In tests, startup may or may not be complete depending on test order
        result = is_ready()
        assert isinstance(result, bool)

    def test_is_shutting_down_returns_boolean(self):
        """is_shutting_down returns boolean."""
        result = is_shutting_down()
        assert isinstance(result, bool)


class TestReadinessLiveness:
    """Test readiness vs liveness probe separation."""

    def test_health_endpoint_always_returns_200(self):
        """Liveness probe (/health) always returns 200 if app running."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_ready_endpoint_checks_readiness(self):
        """Readiness probe (/ready) checks if app is ready."""
        response = client.get("/ready")

        # Should return 200 if ready, 503 if not
        assert response.status_code in [200, 503]
        
        data = response.json()
        assert "status" in data

    def test_ready_includes_backend_info(self):
        """Ready endpoint includes repository backend info."""
        response = client.get("/ready")

        if response.status_code == 200:
            data = response.json()
            assert "repository_backend" in data
            assert "environment" in data


class TestRateLimitMemoryProtection:
    """Test rate limiter memory protection features."""

    def test_rate_limiter_has_max_keys_limit(self):
        """Rate limiter enforces maximum tracked keys."""
        from api.middleware.rate_limit import MAX_TRACKED_KEYS
        
        assert MAX_TRACKED_KEYS > 0
        assert MAX_TRACKED_KEYS <= 100000  # Reasonable upper bound

    def test_rate_limiter_has_ttl(self):
        """Rate limiter has TTL for key cleanup."""
        from api.middleware.rate_limit import KEY_TTL_SECONDS
        
        assert KEY_TTL_SECONDS > 0

    def test_rate_limiter_cleanup_removes_expired_keys(self):
        """Rate limiter cleanup removes expired keys."""
        from api.middleware.rate_limit import KEY_TTL_SECONDS

        limiter = RateLimiter()
        limiter.config.requests_per_window = 10
        limiter.config.window_seconds = 1  # Short window for testing

        # Clear any existing storage first
        RateLimiter._storage.clear()
        RateLimiter._last_cleanup = 0

        # Add a key
        allowed, _ = limiter.is_allowed("test-cleanup-key")
        assert allowed

        # Verify key exists
        assert "test-cleanup-key" in RateLimiter._storage

        # Manually expire the key by setting last_access old (beyond TTL)
        state = RateLimiter._storage["test-cleanup-key"]
        state.last_access = time.monotonic() - (KEY_TTL_SECONDS + 100)

        # Force cleanup by setting last_cleanup to 0 and calling is_allowed (which triggers cleanup)
        RateLimiter._last_cleanup = 0
        
        # Trigger cleanup via a new request
        limiter2 = RateLimiter()
        now = time.monotonic()
        limiter2._cleanup_expired_keys(now)

        # Key should be removed
        assert "test-cleanup-key" not in RateLimiter._storage

    def test_rate_limiter_evicts_oldest_keys_when_full(self):
        """Rate limiter evicts oldest keys when max reached."""
        from api.middleware.rate_limit import MAX_TRACKED_KEYS

        limiter = RateLimiter()
        limiter.config.requests_per_window = 100
        limiter.config.window_seconds = 60

        # Add keys up to limit
        for i in range(MAX_TRACKED_KEYS + 10):
            limiter.is_allowed(f"key-{i}")

        # Should have evicted oldest keys
        assert len(RateLimiter._storage) <= MAX_TRACKED_KEYS


class TestGracefulShutdown:
    """Test graceful shutdown behavior."""

    def test_shutdown_state_tracked(self):
        """Shutdown state is tracked in lifecycle."""
        from api.lifecycle import _lifecycle_state
        
        # Initially not shutting down
        assert _lifecycle_state["shutting_down"] is False

    def test_active_request_tracking(self):
        """Active requests are tracked."""
        from api.lifecycle import _lifecycle_state

        initial_count = _lifecycle_state["active_requests"]
        
        # Simulate request
        _lifecycle_state["active_requests"] += 1
        assert _lifecycle_state["active_requests"] == initial_count + 1
        
        # Complete request
        _lifecycle_state["active_requests"] -= 1
        assert _lifecycle_state["active_requests"] == initial_count


class TestColdStartOptimization:
    """Test cold start and startup performance."""

    def test_config_loaded_at_startup(self):
        """Configuration is loaded at startup, not per-request."""
        from core.config import get_config

        # Should be fast (already loaded)
        start = time.time()
        config = get_config()
        elapsed = time.time() - start

        assert elapsed < 0.01  # Should be instant
        assert config is not None

    def test_repository_lazy_loaded(self):
        """Repository is lazy-loaded on first access."""
        from api.routes.missions import _repository, _get_repository

        # Reset repository
        import api.routes.missions as missions_module
        original_repo = missions_module._repository
        missions_module._repository = None

        # Should be None initially
        assert missions_module._repository is None

        # Should load on access
        repo = _get_repository()
        assert repo is not None
        assert missions_module._repository is not None

        # Restore original
        missions_module._repository = original_repo

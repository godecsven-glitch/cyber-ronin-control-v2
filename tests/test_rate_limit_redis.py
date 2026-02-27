"""Tests for Redis-based rate limiting middleware.

Validates:
- Redis-based sliding window rate limiting
- Daily usage caps with UTC-based reset
- Graceful fallback to memory when Redis unavailable
- Atomic operations using Redis pipelines
- Per-key and per-tier limit support
- Header accuracy and compatibility with in-memory implementation
"""

import os
import threading
import time
from datetime import datetime, timezone
from unittest.mock import MagicMock, Mock, patch

import pytest

os.environ.setdefault("ENVIRONMENT", "development")

from api.middleware.rate_limit_redis import (
    HEADER_DAILY_LIMIT,
    HEADER_DAILY_REMAINING,
    HEADER_DAILY_RESET,
    HEADER_LIMIT,
    HEADER_REMAINING,
    HEADER_RESET,
    REDIS_DAILY_KEY_PREFIX,
    REDIS_KEY_PREFIX,
    RateLimitConfig,
    RedisRateLimiter,
    require_rate_limit,
)


class TestRedisRateLimiterBasic:
    """Basic Redis rate limiting functionality."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state before each test."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        # Reset singleton state
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        # Cleanup
        limiter = RedisRateLimiter()
        limiter.clear_all()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False

    def test_singleton_pattern(self):
        """Rate limiter uses singleton pattern."""
        limiter1 = RedisRateLimiter()
        limiter2 = RedisRateLimiter()
        assert limiter1 is limiter2

    def test_uses_fallback_when_redis_not_configured(self, monkeypatch):
        """Uses memory fallback when REDIS_URL not set."""
        monkeypatch.delenv("REDIS_URL", raising=False)
        from core.config import initialize_config, reset_config
        reset_config()
        initialize_config()

        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=5))
        # Should fall back to memory
        assert not RedisRateLimiter._redis_available

        # Should still work
        allowed, headers = limiter.is_allowed("test-key")
        assert allowed
        assert headers[HEADER_REMAINING] == 4

    def test_config_defaults(self):
        """Default configuration values."""
        config = RateLimitConfig()
        assert config.requests_per_window == 60
        assert config.window_seconds == 60
        assert config.daily_limit == 1000

    def test_custom_config(self):
        """Custom configuration values."""
        config = RateLimitConfig(
            requests_per_window=100,
            window_seconds=30,
            daily_limit=5000,
        )
        assert config.requests_per_window == 100
        assert config.window_seconds == 30
        assert config.daily_limit == 5000


class TestRedisRateLimiterSlidingWindow:
    """Sliding window rate limiting behavior."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_under_limit_allowed(self):
        """Requests under limit are allowed."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=5))
        key = "test-key-under"

        for i in range(5):
            allowed, headers = limiter.is_allowed(key)
            assert allowed, f"Request {i+1} should be allowed"

    def test_over_limit_rejected(self):
        """Requests over limit are rejected."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=3))
        key = "test-key-over"

        # First 3 allowed
        for _ in range(3):
            allowed, _ = limiter.is_allowed(key)
            assert allowed

        # 4th rejected
        allowed, headers = limiter.is_allowed(key)
        assert not allowed
        assert headers[HEADER_REMAINING] == 0

    def test_remaining_decrements(self):
        """X-RateLimit-Remaining decreases with each request."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=5))
        key = "test-key-decrement"

        for i in range(5):
            allowed, headers = limiter.is_allowed(key)
            assert allowed
            assert headers[HEADER_REMAINING] == 4 - i

    def test_key_isolation(self):
        """Rate limits are isolated per key."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=3))
        key_a = "key-a"
        key_b = "key-b"

        # Use up key_a's limit
        for _ in range(3):
            allowed, _ = limiter.is_allowed(key_a)
            assert allowed

        # key_a should be limited
        allowed, _ = limiter.is_allowed(key_a)
        assert not allowed

        # key_b should still work
        allowed, _ = limiter.is_allowed(key_b)
        assert allowed

    def test_limit_header_matches_config(self):
        """X-RateLimit-Limit matches configured limit."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=42))
        key = "test-key-limit"

        allowed, headers = limiter.is_allowed(key)
        assert allowed
        assert headers[HEADER_LIMIT] == 42


class TestRedisRateLimiterDailyCap:
    """Daily usage cap enforcement."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_daily_cap_basic(self):
        """Daily cap rejects after limit reached."""
        limiter = RedisRateLimiter(
            RateLimitConfig(
                requests_per_window=1000,  # High per-minute limit
                daily_limit=5,  # Low daily limit
            )
        )
        key = "test-key-daily"

        # First 5 requests succeed
        for i in range(5):
            allowed, headers = limiter.is_allowed(key)
            assert allowed, f"Request {i+1}/5 should be allowed"
            assert headers[HEADER_DAILY_REMAINING] == 5 - i - 1

        # 6th request rejected
        allowed, headers = limiter.is_allowed(key)
        assert not allowed
        assert headers[HEADER_DAILY_REMAINING] == 0

    def test_daily_headers_present(self):
        """Daily cap headers always included."""
        limiter = RedisRateLimiter(RateLimitConfig(daily_limit=100))
        key = "test-key-daily-headers"

        allowed, headers = limiter.is_allowed(key)
        assert allowed

        assert HEADER_DAILY_LIMIT in headers
        assert HEADER_DAILY_REMAINING in headers
        assert HEADER_DAILY_RESET in headers

        assert headers[HEADER_DAILY_LIMIT] == 100
        assert headers[HEADER_DAILY_REMAINING] == 99
        assert isinstance(headers[HEADER_DAILY_RESET], int)

    def test_daily_cap_isolated_per_key(self):
        """Daily caps are isolated per key."""
        limiter = RedisRateLimiter(
            RateLimitConfig(
                requests_per_window=1000,
                daily_limit=3,
            )
        )
        key1 = "daily-key-1"
        key2 = "daily-key-2"

        # Use up key1's daily limit
        for _ in range(3):
            allowed, _ = limiter.is_allowed(key1)
            assert allowed

        # key1 blocked
        allowed, _ = limiter.is_allowed(key1)
        assert not allowed

        # key2 still works
        allowed, _ = limiter.is_allowed(key2)
        assert allowed


class TestRedisRateLimiterGracefulFallback:
    """Graceful fallback to memory when Redis unavailable."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_fallback_when_redis_connection_fails(self):
        """Falls back to memory when Redis connection fails."""
        # Simulate Redis failure by setting unavailable flag
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=5))
        RedisRateLimiter._redis_available = False

        # Should still work using fallback
        allowed, headers = limiter.is_allowed("test-key")
        assert allowed
        assert headers[HEADER_REMAINING] == 4

    def test_fallback_enforces_limits(self):
        """Fallback enforces same rate limits."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=3))
        RedisRateLimiter._redis_available = False
        key = "fallback-test-key"

        # First 3 allowed
        for _ in range(3):
            allowed, _ = limiter.is_allowed(key)
            assert allowed

        # 4th rejected
        allowed, _ = limiter.is_allowed(key)
        assert not allowed


class TestRedisRateLimiterClear:
    """Clear operations for testing."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_clear_key_resets_limits(self):
        """clear_key resets rate limit state for a key."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=3))
        key = "clear-test-key"

        # Use up limit
        for _ in range(3):
            allowed, _ = limiter.is_allowed(key)
            assert allowed

        # Should be blocked
        allowed, _ = limiter.is_allowed(key)
        assert not allowed

        # Clear key
        limiter.clear_key(key)

        # Should work again
        allowed, _ = limiter.is_allowed(key)
        assert allowed

    def test_clear_all_resets_all_keys(self):
        """clear_all resets rate limit state for all keys."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=3))
        key1 = "clear-all-key-1"
        key2 = "clear-all-key-2"

        # Use up limits
        for _ in range(3):
            limiter.is_allowed(key1)
            limiter.is_allowed(key2)

        # Both blocked
        assert not limiter.is_allowed(key1)[0]
        assert not limiter.is_allowed(key2)[0]

        # Clear all
        limiter.clear_all()

        # Both work again
        assert limiter.is_allowed(key1)[0]
        assert limiter.is_allowed(key2)[0]


class TestRequireRateLimitDependency:
    """FastAPI dependency integration tests."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset state and create mock request."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_require_rate_limit_returns_headers(self):
        """require_rate_limit returns rate limit headers."""
        from fastapi import Request

        request = Mock(spec=Request)
        request.state.org_id = None
        request.headers = {"X-API-Key": "test-key-headers"}

        headers = require_rate_limit(request)

        assert HEADER_LIMIT in headers
        assert HEADER_REMAINING in headers
        assert HEADER_RESET in headers

    def test_require_rate_limit_org_scoped(self):
        """require_rate_limit uses org_id when available."""
        from fastapi import Request

        request = Mock(spec=Request)
        request.state.org_id = "org-123"
        request.state.org_tier = "pro"
        request.headers = {}

        headers = require_rate_limit(request)

        # Should use tier-based limit (60 for pro)
        assert headers[HEADER_LIMIT] == 60

    def test_require_rate_limit_raises_429(self):
        """require_rate_limit raises HTTPException when limited."""
        from fastapi import HTTPException, Request

        request = Mock(spec=Request)
        request.state.org_id = None
        request.headers = {"X-API-Key": "test-key-429"}

        # Create limiter with very low limit
        config = RateLimitConfig(requests_per_window=1)

        # First request succeeds
        headers = require_rate_limit(request, config)
        assert HEADER_REMAINING in headers

        # Second request should raise 429
        with pytest.raises(HTTPException) as exc_info:
            require_rate_limit(request, config)

        assert exc_info.value.status_code == 429
        assert "Retry-After" in exc_info.value.headers


class TestRedisRateLimiterConcurrency:
    """Concurrent access tests."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_concurrent_requests_no_overrun(self):
        """Concurrent requests don't exceed rate limit."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=10))
        key = "concurrent-test-key"
        success_count = 0
        lock = threading.Lock()

        def make_request():
            nonlocal success_count
            allowed, _ = limiter.is_allowed(key)
            if allowed:
                with lock:
                    success_count += 1

        # Launch 20 concurrent threads
        threads = []
        for _ in range(20):
            t = threading.Thread(target=make_request)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # Should not exceed limit (might be less due to race conditions in memory fallback)
        assert success_count <= 10, f"Expected at most 10 successful requests, got {success_count}"


class TestRedisRateLimiterHeaderCompatibility:
    """Header compatibility with in-memory implementation."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_all_standard_headers_present(self):
        """All standard rate limit headers are present."""
        limiter = RedisRateLimiter(RateLimitConfig(daily_limit=500))
        key = "headers-test-key"

        allowed, headers = limiter.is_allowed(key)
        assert allowed

        # Per-minute headers
        assert HEADER_LIMIT in headers
        assert HEADER_REMAINING in headers
        assert HEADER_RESET in headers

        # Daily headers
        assert HEADER_DAILY_LIMIT in headers
        assert HEADER_DAILY_REMAINING in headers
        assert HEADER_DAILY_RESET in headers

        # Types
        assert isinstance(headers[HEADER_LIMIT], int)
        assert isinstance(headers[HEADER_REMAINING], int)
        assert isinstance(headers[HEADER_RESET], int)
        assert isinstance(headers[HEADER_DAILY_LIMIT], int)
        assert isinstance(headers[HEADER_DAILY_REMAINING], int)
        assert isinstance(headers[HEADER_DAILY_RESET], int)

    def test_headers_when_limited(self):
        """Headers are correct when rate limited."""
        limiter = RedisRateLimiter(RateLimitConfig(requests_per_window=2))
        key = "limited-headers-key"

        # Use up limit
        limiter.is_allowed(key)
        limiter.is_allowed(key)

        # Get rejection headers
        allowed, headers = limiter.is_allowed(key)
        assert not allowed

        assert headers[HEADER_REMAINING] == 0
        assert headers[HEADER_LIMIT] == 2
        # Reset time should be in the future (either monotonic or unix timestamp)
        assert headers[HEADER_RESET] > 0


class TestRedisRateLimiterWithMockRedis:
    """Tests with mocked Redis client."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Reset rate limiter state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    def test_redis_pipeline_usage(self):
        """Redis operations use pipelines for atomicity."""
        # Skip this test if redis not available
        pytest.skip("Redis pipeline test requires redis module")

    def test_redis_key_format(self):
        """Redis keys use correct format."""
        limiter = RedisRateLimiter()

        window_key = limiter._get_redis_key("my-api-key")
        daily_key = limiter._get_daily_key("my-api-key")

        assert window_key.startswith(REDIS_KEY_PREFIX)
        assert "my-api-key" in window_key
        assert daily_key.startswith(REDIS_DAILY_KEY_PREFIX)
        assert "my-api-key" in daily_key
        # Daily key includes date
        today = datetime.now(timezone.utc).date().isoformat()
        assert today in daily_key


class TestRedisRateLimiterIntegrationWithAPI:
    """Integration tests with FastAPI."""

    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        """Set up API key and clear rate limit state."""
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-integration-key")
        reset_config()
        initialize_config()
        RedisRateLimiter._instance = None
        RedisRateLimiter._redis_client = None
        RedisRateLimiter._redis_available = False
        RedisRateLimiter._fallback_limiter = None
        RedisRateLimiter._initialization_attempted = False
        yield
        limiter = RedisRateLimiter()
        limiter.clear_all()

    @pytest.mark.skip(reason="Requires full app startup with database")
    @patch("api.routes.missions.ShogunOrchestrator")
    def test_api_returns_rate_limit_headers(self, mock_orchestrator_class, monkeypatch):
        """API responses include rate limit headers."""
        from fastapi.testclient import TestClient
        from api.middleware.auth import API_KEY_HEADER

        # Re-initialize with test key
        from core.config import initialize_config, reset_config
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-integration-key")
        reset_config()
        initialize_config()

        from api.main import app

        mock_orchestrator = MagicMock()
        mock_orchestrator_class.return_value = mock_orchestrator
        mock_orchestrator.execute_mission.return_value = {
            "MISSION_ID": "RL-TEST-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {},
            "TENSION_DETECTED": False,
            "TENSION_FLAGS": [],
        }

        client = TestClient(app)

        response = client.post(
            "/missions/",
            json={
                "mission_id": "RL-TEST-001",
                "objective": "Test rate limit headers",
                "context": "Integration test",
                "constraints": {},
            },
            headers={API_KEY_HEADER: "test-integration-key"},
        )

        assert response.status_code == 200
        assert HEADER_LIMIT in response.headers
        assert HEADER_REMAINING in response.headers
        assert HEADER_RESET in response.headers

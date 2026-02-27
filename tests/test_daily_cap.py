"""Tests for daily usage cap enforcement.

Validates:
- Daily cap is enforced atomically
- UTC-based reset logic works correctly
- No race conditions under concurrency
- Daily cap and per-minute rate limit interact properly
"""

import os
import threading
import time
from datetime import datetime, timezone

import pytest

os.environ.setdefault("ENVIRONMENT", "development")

from api.middleware.rate_limit import RateLimiter, RateLimitConfig, RateLimitState


class TestDailyCapEnforcement:
    """Test daily usage caps with atomic enforcement."""

    def test_daily_cap_basic(self):
        """Daily cap rejects after limit reached."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=1000,  # High per-minute limit
                window_seconds=60,
                daily_limit=5,  # Low daily limit for testing
            )
        )
        limiter.clear_all()

        api_key = "test-key-daily-cap"

        # First 5 requests should succeed
        for i in range(5):
            allowed, headers = limiter.is_allowed(api_key)
            assert allowed, f"Request {i+1}/5 should be allowed"
            assert headers["X-DailyLimit-Remaining"] == 5 - i - 1

        # 6th request should be rejected (daily limit hit)
        allowed, headers = limiter.is_allowed(api_key)
        assert not allowed, "Request 6 should be rejected (daily limit reached)"
        assert headers["X-DailyLimit-Remaining"] == 0

    def test_daily_reset_on_utc_date_change(self):
        """Daily usage resets when UTC date changes."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=1000,
                window_seconds=60,
                daily_limit=3,
            )
        )
        limiter.clear_all()

        api_key = "test-key-reset"

        # Consume daily limit
        for _ in range(3):
            allowed, _ = limiter.is_allowed(api_key)
            assert allowed

        # Should now be blocked
        allowed, _ = limiter.is_allowed(api_key)
        assert not allowed

        # Manually simulate UTC date change by resetting last_reset_date
        with limiter._storage_lock:
            state = limiter._storage[api_key]
            with state.lock:
                # Simulate next day
                yesterday = datetime.now(timezone.utc).date().replace(day=1)
                state.last_reset_date = yesterday.isoformat()

        # Should now be allowed again (reset triggered)
        allowed, headers = limiter.is_allowed(api_key)
        assert allowed, "Should be allowed after date change"
        assert headers["X-DailyLimit-Remaining"] == 2  # 3 - 1 used

    def test_daily_cap_per_key_isolation(self):
        """Daily caps are isolated per API key."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=1000,
                window_seconds=60,
                daily_limit=2,
            )
        )
        limiter.clear_all()

        key1 = "test-key-1"
        key2 = "test-key-2"

        # Consume key1's daily limit
        for _ in range(2):
            allowed, _ = limiter.is_allowed(key1)
            assert allowed

        # key1 should be blocked
        allowed, _ = limiter.is_allowed(key1)
        assert not allowed

        # key2 should still work
        allowed, _ = limiter.is_allowed(key2)
        assert allowed, "key2 should have its own daily limit"

    def test_concurrent_daily_cap_no_overrun(self):
        """Concurrent requests don't cause daily cap overrun."""
        daily_limit = 10
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=1000,  # High per-minute limit
                window_seconds=60,
                daily_limit=daily_limit,
            )
        )
        limiter.clear_all()

        api_key = "test-key-concurrent"
        success_count = 0
        lock = threading.Lock()

        def make_request():
            nonlocal success_count
            allowed, _ = limiter.is_allowed(api_key)
            if allowed:
                with lock:
                    success_count += 1

        # Launch 20 concurrent threads (2x daily limit)
        threads = []
        for _ in range(20):
            t = threading.Thread(target=make_request)
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        # Exactly daily_limit requests should have succeeded
        assert success_count == daily_limit, (
            f"Expected exactly {daily_limit} successful requests, "
            f"got {success_count} (potential race condition)"
        )

    def test_daily_cap_and_rate_limit_interaction(self):
        """Daily cap and per-minute rate limit both enforced."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=3,  # Low per-minute limit
                window_seconds=60,
                daily_limit=10,  # Higher daily limit
            )
        )
        limiter.clear_all()

        api_key = "test-key-interaction"

        # First 3 requests succeed (both limits pass)
        for i in range(3):
            allowed, headers = limiter.is_allowed(api_key)
            assert allowed, f"Request {i+1} should pass both limits"
            assert headers["X-RateLimit-Remaining"] == 3 - i - 1
            assert headers["X-DailyLimit-Remaining"] == 10 - i - 1

        # 4th request hits per-minute limit (not daily)
        allowed, headers = limiter.is_allowed(api_key)
        assert not allowed, "Should hit per-minute rate limit"
        assert headers["X-RateLimit-Remaining"] == 0
        assert headers["X-DailyLimit-Remaining"] == 7  # Still has daily quota

    def test_daily_cap_headers_present(self):
        """Daily cap headers are always included in response."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=60,
                window_seconds=60,
                daily_limit=1000,
            )
        )
        limiter.clear_all()

        api_key = "test-key-headers"

        allowed, headers = limiter.is_allowed(api_key)
        assert allowed

        # Check all daily headers present
        assert "X-DailyLimit-Limit" in headers
        assert "X-DailyLimit-Remaining" in headers
        assert "X-DailyLimit-Reset" in headers

        assert headers["X-DailyLimit-Limit"] == 1000
        assert headers["X-DailyLimit-Remaining"] == 999
        assert isinstance(headers["X-DailyLimit-Reset"], int)

    def test_clear_key_resets_daily_usage(self):
        """clear_key resets both rate limit and daily usage."""
        limiter = RateLimiter(
            RateLimitConfig(
                requests_per_window=60,
                window_seconds=60,
                daily_limit=5,
            )
        )
        limiter.clear_all()

        api_key = "test-key-clear"

        # Consume some daily quota
        for _ in range(3):
            limiter.is_allowed(api_key)

        # Verify usage
        allowed, headers = limiter.is_allowed(api_key)
        assert headers["X-DailyLimit-Remaining"] == 1

        # Clear key
        limiter.clear_key(api_key)

        # Should be fully reset
        allowed, headers = limiter.is_allowed(api_key)
        assert allowed
        assert headers["X-DailyLimit-Remaining"] == 4  # 5 - 1 (just used)

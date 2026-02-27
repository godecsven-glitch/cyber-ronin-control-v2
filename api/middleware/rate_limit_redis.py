"""Redis-based rate limiting middleware - distributed sliding window with daily caps.

This module provides a Redis-backed rate limiter that maintains the same interface
as the in-memory implementation for horizontal scaling support.

Features:
- Sliding window rate limiting using Redis sorted sets
- Daily usage caps with UTC-based reset
- Graceful fallback to memory-based limiter if Redis unavailable
- Atomic operations using Redis pipelines
- Per-key and per-tier limit support
"""

import logging
import time
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import ClassVar

from fastapi import HTTPException, Request, status

from core.config import get_config
from core.constants import TIER_ENTERPRISE, TIER_RATE_LIMITS_PER_MINUTE

logger = logging.getLogger(__name__)

# Default rate limit configuration
DEFAULT_REQUESTS_PER_MINUTE = 60
DEFAULT_WINDOW_SECONDS = 60

# Header names
HEADER_LIMIT = "X-RateLimit-Limit"
HEADER_REMAINING = "X-RateLimit-Remaining"
HEADER_RESET = "X-RateLimit-Reset"
HEADER_DAILY_LIMIT = "X-DailyLimit-Limit"
HEADER_DAILY_REMAINING = "X-DailyLimit-Remaining"
HEADER_DAILY_RESET = "X-DailyLimit-Reset"

# Redis key prefixes
REDIS_KEY_PREFIX = "rl:window"
REDIS_DAILY_KEY_PREFIX = "rl:daily"


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""

    requests_per_window: int = DEFAULT_REQUESTS_PER_MINUTE
    window_seconds: int = DEFAULT_WINDOW_SECONDS
    daily_limit: int = 1000  # Default daily cap


class RedisConnectionError(Exception):
    """Raised when Redis connection fails."""

    pass


class RedisRateLimiter:
    """
    Redis-based sliding window rate limiter per API key.

    Uses Redis sorted sets for atomic sliding window tracking:
    - Each request is added as a member with timestamp as score
    - Expired entries are removed using ZREMRANGEBYSCORE
    - Current count is obtained via ZCARD
    - Daily counters use simple INCR with EXPIREAT for UTC midnight reset

    Features graceful fallback to memory-based limiter if Redis is unavailable.
    """

    _instance: ClassVar["RedisRateLimiter | None"] = None
    _instance_lock: ClassVar[threading.Lock] = threading.Lock()

    _redis_client: ClassVar = None
    _redis_available: ClassVar[bool] = False
    _fallback_limiter: ClassVar = None
    _initialization_attempted: ClassVar[bool] = False

    def __new__(cls, *args, **kwargs):
        """Singleton pattern to ensure single Redis connection pool."""
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config: RateLimitConfig | None = None):
        """Initialize rate limiter with configuration."""
        self.config = config or RateLimitConfig()
        self._initialize_redis()

    def _initialize_redis(self) -> None:
        """Initialize Redis connection if not already done."""
        if RedisRateLimiter._initialization_attempted:
            return

        with RedisRateLimiter._instance_lock:
            if RedisRateLimiter._initialization_attempted:
                return

            RedisRateLimiter._initialization_attempted = True

            try:
                config = get_config()
                if not config.redis_url:
                    logger.info("Redis URL not configured, using memory fallback")
                    self._setup_fallback()
                    return

                import redis

                # Parse Redis URL and create connection
                RedisRateLimiter._redis_client = redis.from_url(
                    config.redis_url,
                    db=config.redis_rate_limit_db,
                    socket_connect_timeout=config.redis_connect_timeout,
                    socket_timeout=config.redis_socket_timeout,
                    decode_responses=True,
                )

                # Test connection
                RedisRateLimiter._redis_client.ping()
                RedisRateLimiter._redis_available = True
                logger.info("Redis rate limiter initialized successfully")

            except ImportError:
                logger.warning("redis package not installed, using memory fallback")
                self._setup_fallback()
            except Exception as e:
                logger.warning(f"Redis connection failed, using memory fallback: {e}")
                self._setup_fallback()

    def _setup_fallback(self) -> None:
        """Setup fallback to memory-based limiter."""
        RedisRateLimiter._redis_available = False
        if RedisRateLimiter._fallback_limiter is None:
            from api.middleware.rate_limit import RateLimiter as MemoryLimiter
            RedisRateLimiter._fallback_limiter = MemoryLimiter(self.config)
        logger.info("Memory-based fallback rate limiter ready")

    def _get_redis_key(self, api_key: str, suffix: str = "") -> str:
        """Generate Redis key for rate limit tracking."""
        if suffix:
            return f"{REDIS_KEY_PREFIX}:{suffix}:{api_key}"
        return f"{REDIS_KEY_PREFIX}:{api_key}"

    def _get_daily_key(self, api_key: str) -> str:
        """Generate Redis key for daily usage tracking."""
        today = datetime.now(timezone.utc).date().isoformat()
        return f"{REDIS_DAILY_KEY_PREFIX}:{today}:{api_key}"

    def _get_midnight_timestamp(self) -> int:
        """Get Unix timestamp for next UTC midnight."""
        tomorrow = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        # Add one day to get next midnight
        from datetime import timedelta
        tomorrow = tomorrow + timedelta(days=1)
        return int(tomorrow.timestamp())

    def _is_redis_available(self) -> bool:
        """Check if Redis is currently available."""
        if not RedisRateLimiter._redis_available:
            return False

        try:
            RedisRateLimiter._redis_client.ping()
            return True
        except Exception:
            logger.warning("Redis ping failed, switching to fallback")
            RedisRateLimiter._redis_available = False
            self._setup_fallback()
            return False

    def is_allowed(self, api_key: str) -> tuple[bool, dict[str, int]]:
        """
        Check if request is allowed under rate limit and daily cap.

        Uses Redis pipelines for atomic operations:
        1. Remove expired entries from sliding window
        2. Count current entries in window
        3. Check daily usage counter
        4. If allowed: add current request to window and increment daily counter

        Args:
            api_key: The API key to check

        Returns:
            Tuple of (allowed, headers_dict)
        """
        # Use fallback if Redis not available
        if not self._is_redis_available():
            if RedisRateLimiter._fallback_limiter:
                # Ensure fallback has same config
                RedisRateLimiter._fallback_limiter.config = self.config
                return RedisRateLimiter._fallback_limiter.is_allowed(api_key)
            # No fallback available - deny request
            logger.error("No rate limiter available (Redis down, no fallback)")
            return False, {
                HEADER_LIMIT: self.config.requests_per_window,
                HEADER_REMAINING: 0,
                HEADER_RESET: int(time.time() + self.config.window_seconds),
                HEADER_DAILY_LIMIT: self.config.daily_limit,
                HEADER_DAILY_REMAINING: 0,
                HEADER_DAILY_RESET: self._get_midnight_timestamp(),
            }

        try:
            return self._check_rate_limit_redis(api_key)
        except Exception as e:
            logger.warning(f"Redis operation failed, using fallback: {e}")
            RedisRateLimiter._redis_available = False
            self._setup_fallback()
            if RedisRateLimiter._fallback_limiter:
                RedisRateLimiter._fallback_limiter.config = self.config
                return RedisRateLimiter._fallback_limiter.is_allowed(api_key)
            raise

    def _check_rate_limit_redis(self, api_key: str) -> tuple[bool, dict[str, int]]:
        """Execute rate limit check using Redis."""
        import redis

        r = RedisRateLimiter._redis_client
        window_key = self._get_redis_key(api_key)
        daily_key = self._get_daily_key(api_key)

        now = time.time()
        window_start = now - self.config.window_seconds
        midnight_ts = self._get_midnight_timestamp()

        pipe = r.pipeline()

        # Step 1: Remove expired entries from sliding window
        pipe.zremrangebyscore(window_key, 0, window_start)

        # Step 2: Count current entries in window
        pipe.zcard(window_key)

        # Step 3: Get daily usage
        pipe.get(daily_key)

        # Execute pipeline
        results = pipe.execute()
        _, current_count, daily_usage_str = results

        daily_usage = int(daily_usage_str) if daily_usage_str else 0

        # Calculate reset time for window (oldest entry + window_seconds, or now + window_seconds if empty)
        reset_time = int(now + self.config.window_seconds)
        if current_count > 0:
            # Get oldest entry's timestamp
            oldest = r.zrange(window_key, 0, 0, withscores=True)
            if oldest:
                reset_time = int(oldest[0][1] + self.config.window_seconds)

        # Prepare headers
        headers = {
            HEADER_LIMIT: self.config.requests_per_window,
            HEADER_REMAINING: max(0, self.config.requests_per_window - current_count - 1),
            HEADER_RESET: reset_time,
            HEADER_DAILY_LIMIT: self.config.daily_limit,
            HEADER_DAILY_REMAINING: max(0, self.config.daily_limit - daily_usage),
            HEADER_DAILY_RESET: midnight_ts,
        }

        # Check daily cap FIRST (hard ceiling)
        if daily_usage >= self.config.daily_limit:
            headers[HEADER_DAILY_REMAINING] = 0
            headers[HEADER_REMAINING] = 0
            logger.warning(
                f"Daily limit exceeded for key",
                extra={
                    "api_key_prefix": api_key[:8] if len(api_key) > 8 else "short",
                    "daily_limit": self.config.daily_limit,
                    "daily_usage": daily_usage,
                },
            )
            return False, headers

        # Check per-minute rate limit
        if current_count >= self.config.requests_per_window:
            headers[HEADER_REMAINING] = 0
            return False, headers

        # Request is allowed - add to window and increment daily counter
        pipe = r.pipeline()

        # Add current timestamp to sliding window
        pipe.zadd(window_key, {str(now): now})

        # Set expiration on window key (window_seconds + small buffer)
        pipe.expire(window_key, self.config.window_seconds + 10)

        # Increment daily counter
        pipe.incr(daily_key)

        # Set expiration on daily key (until next midnight)
        pipe.expireat(daily_key, midnight_ts)

        pipe.execute()

        # Update remaining counts after increment
        headers[HEADER_REMAINING] = max(0, self.config.requests_per_window - current_count - 1)
        headers[HEADER_DAILY_REMAINING] = max(0, self.config.daily_limit - daily_usage - 1)

        return True, headers

    def clear_key(self, api_key: str) -> None:
        """Clear rate limit state for a key (test utility)."""
        if not self._is_redis_available():
            if RedisRateLimiter._fallback_limiter:
                RedisRateLimiter._fallback_limiter.clear_key(api_key)
            return

        try:
            r = RedisRateLimiter._redis_client
            window_key = self._get_redis_key(api_key)
            daily_key = self._get_daily_key(api_key)
            r.delete(window_key, daily_key)
        except Exception as e:
            logger.warning(f"Redis clear_key failed: {e}")
            if RedisRateLimiter._fallback_limiter:
                RedisRateLimiter._fallback_limiter.clear_key(api_key)

    def clear_all(self) -> None:
        """Clear all rate limit state (test utility)."""
        if not self._is_redis_available():
            if RedisRateLimiter._fallback_limiter:
                RedisRateLimiter._fallback_limiter.clear_all()
            return

        try:
            r = RedisRateLimiter._redis_client
            # Find and delete all rate limit keys
            for key in r.scan_iter(match=f"{REDIS_KEY_PREFIX}:*"):
                r.delete(key)
            for key in r.scan_iter(match=f"{REDIS_DAILY_KEY_PREFIX}:*"):
                r.delete(key)
        except Exception as e:
            logger.warning(f"Redis clear_all failed: {e}")
            if RedisRateLimiter._fallback_limiter:
                RedisRateLimiter._fallback_limiter.clear_all()

    def get_stats(self, api_key: str) -> dict:
        """Get current rate limit stats for a key (for monitoring)."""
        if not self._is_redis_available():
            if RedisRateLimiter._fallback_limiter:
                return {"source": "fallback_memory"}
            return {"error": "no_limiter_available"}

        try:
            r = RedisRateLimiter._redis_client
            window_key = self._get_redis_key(api_key)
            daily_key = self._get_daily_key(api_key)

            now = time.time()
            window_start = now - self.config.window_seconds

            pipe = r.pipeline()
            pipe.zremrangebyscore(window_key, 0, window_start)
            pipe.zcard(window_key)
            pipe.get(daily_key)
            pipe.ttl(window_key)
            pipe.ttl(daily_key)

            results = pipe.execute()
            current_count = results[1]
            daily_usage = int(results[2]) if results[2] else 0
            window_ttl = results[3]
            daily_ttl = results[4]

            return {
                "source": "redis",
                "api_key_prefix": api_key[:8] if len(api_key) > 8 else api_key,
                "per_minute": {
                    "limit": self.config.requests_per_window,
                    "current": current_count,
                    "remaining": max(0, self.config.requests_per_window - current_count),
                    "ttl_seconds": window_ttl,
                },
                "daily": {
                    "limit": self.config.daily_limit,
                    "current": daily_usage,
                    "remaining": max(0, self.config.daily_limit - daily_usage),
                    "ttl_seconds": daily_ttl,
                },
            }
        except Exception as e:
            logger.warning(f"Redis get_stats failed: {e}")
            return {"error": str(e)}


def require_rate_limit(
    request: Request,
    config: RateLimitConfig | None = None,
) -> dict[str, int]:
    """FastAPI dependency to enforce rate limiting.

    Phase 25 upgrade:
    - Uses Redis-based rate limiter for distributed deployments
    - Graceful fallback to memory-based limiter if Redis unavailable
    - Maintains same interface and headers as previous implementation

    Must be called AFTER require_api_key and require_tier.

    Returns:
        Rate limit headers dict for response

    Raises:
        HTTPException: 429 if rate limit exceeded
    """
    # Determine rate limit scope and per-minute limit
    org_id = getattr(request.state, "org_id", None)
    org_tier = getattr(request.state, "org_tier", TIER_ENTERPRISE)
    app_config = get_config()

    if org_id is not None:
        # Org-scoped rate limiting with tier-based limits
        rate_key = f"org:{org_id}"
        tier_limit = TIER_RATE_LIMITS_PER_MINUTE.get(
            org_tier, TIER_RATE_LIMITS_PER_MINUTE[TIER_ENTERPRISE]
        )
        rate_config = config or RateLimitConfig(
            requests_per_window=tier_limit,
            window_seconds=DEFAULT_WINDOW_SECONDS,
            daily_limit=app_config.daily_mission_limit,
        )
    else:
        # Dev mode / static-key: fall back to raw API key + config limit
        api_key = request.headers.get("X-API-Key")

        if not api_key:
            limit = config.requests_per_window if config else app_config.rate_limit_per_minute
            logger.debug("Rate limiting skipped: no API key")
            return {
                HEADER_LIMIT: limit,
                HEADER_REMAINING: -1,  # Unlimited
                HEADER_RESET: 0,
            }

        rate_key = api_key
        rate_config = config or RateLimitConfig(
            requests_per_window=app_config.rate_limit_per_minute,
            window_seconds=DEFAULT_WINDOW_SECONDS,
            daily_limit=app_config.daily_mission_limit,
        )

    limiter = RedisRateLimiter(rate_config)
    allowed, headers = limiter.is_allowed(rate_key)

    if not allowed:
        logger.warning(
            "Rate limit exceeded",
            extra={
                "rate_key": rate_key[:16],
                "limit": headers[HEADER_LIMIT],
            },
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please slow down.",
            headers={
                "Retry-After": str(headers[HEADER_RESET] - int(time.time())),
                **{k: str(v) for k, v in headers.items()},
            },
        )

    logger.debug("Rate limit check passed", extra={"rate_key": rate_key[:16]})
    return headers

"""Rate limiting middleware - key-scoped sliding window with daily caps."""

import logging
import threading
import time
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


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""

    requests_per_window: int = DEFAULT_REQUESTS_PER_MINUTE
    window_seconds: int = DEFAULT_WINDOW_SECONDS
    daily_limit: int = 1000  # Default daily cap


@dataclass
class RateLimitState:
    """Per-key rate limiting state with daily tracking."""

    # Per-minute rate limiting
    timestamps: list[float] = field(default_factory=list)

    # Daily usage tracking (UTC-based)
    daily_usage: int = 0
    last_reset_date: str = field(default_factory=lambda: datetime.now(timezone.utc).date().isoformat())

    # Concurrency control
    lock: threading.Lock = field(default_factory=threading.Lock)
    last_access: float = field(default_factory=time.monotonic)


# Memory protection settings
MAX_TRACKED_KEYS = 10000  # Maximum number of API keys to track
KEY_TTL_SECONDS = 3600    # Remove keys inactive for 1 hour


class RateLimiter:
    """
    Sliding window rate limiter per API key.

    Thread-safe, deterministic, testable.
    Includes memory protection (max keys, TTL cleanup).
    """

    # Class-level storage shared across instances
    _storage: ClassVar[dict[str, RateLimitState]] = {}
    _storage_lock: ClassVar[threading.Lock] = threading.Lock()
    _last_cleanup: ClassVar[float] = 0
    _cleanup_interval: ClassVar[float] = 60  # Cleanup every 60 seconds

    def __init__(self, config: RateLimitConfig | None = None):
        """Initialize rate limiter with configuration."""
        self.config = config or RateLimitConfig()

    def _cleanup_expired_keys(self, now: float) -> None:
        """Remove expired keys to prevent memory leaks."""
        if now - RateLimiter._last_cleanup < self._cleanup_interval:
            return

        RateLimiter._last_cleanup = now
        expired_threshold = now - KEY_TTL_SECONDS

        keys_to_remove = []
        for key, state in self._storage.items():
            with state.lock:
                if state.last_access < expired_threshold:
                    keys_to_remove.append(key)

        for key in keys_to_remove:
            del self._storage[key]

        if keys_to_remove:
            logger.debug(f"Cleaned up {len(keys_to_remove)} expired rate limit keys")

    def _evict_oldest_if_needed(self) -> None:
        """Evict oldest keys if we hit the max tracked keys limit."""
        if len(self._storage) < MAX_TRACKED_KEYS:
            return

        # Find oldest keys and remove them
        sorted_keys = sorted(
            self._storage.items(),
            key=lambda x: x[1].last_access,
        )

        # Remove oldest 10% of keys
        keys_to_remove = sorted_keys[:MAX_TRACKED_KEYS // 10]
        for key, _ in keys_to_remove:
            del self._storage[key]

        logger.warning(
            f"Rate limit key eviction: removed {len(keys_to_remove)} keys "
            f"(hit limit of {MAX_TRACKED_KEYS})"
        )

    def _check_and_reset_daily(self, state: RateLimitState) -> None:
        """
        Check if UTC date has changed and reset daily usage.

        Must be called while holding state.lock.
        """
        current_date = datetime.now(timezone.utc).date().isoformat()

        if state.last_reset_date != current_date:
            # UTC date changed - reset daily usage
            state.daily_usage = 0
            state.last_reset_date = current_date
            logger.debug(f"Daily usage reset for new UTC date: {current_date}")

    def is_allowed(self, api_key: str) -> tuple[bool, dict[str, int]]:
        """
        Check if request is allowed under rate limit and daily cap.

        Enforces BOTH per-minute and per-day limits atomically.

        Returns:
            Tuple of (allowed, headers_dict)
        """
        now = time.monotonic()
        window_start = now - self.config.window_seconds

        # Get or create state for this key (thread-safe)
        with self._storage_lock:
            # Memory protection: cleanup and eviction
            self._cleanup_expired_keys(now)

            if api_key not in self._storage:
                self._evict_oldest_if_needed()
                self._storage[api_key] = RateLimitState()

            state = self._storage[api_key]
            state.last_access = now

        # Check and update under per-key lock (ATOMIC)
        with state.lock:
            # 1. Check and reset daily usage if UTC date changed
            self._check_and_reset_daily(state)

            # 2. Check daily cap FIRST (hard ceiling)
            if state.daily_usage >= self.config.daily_limit:
                # Daily limit exceeded - reject immediately
                tomorrow_utc = datetime.now(timezone.utc).replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
                tomorrow_utc = tomorrow_utc.replace(day=tomorrow_utc.day + 1)
                daily_reset_timestamp = int(tomorrow_utc.timestamp())

                headers = {
                    HEADER_LIMIT: self.config.requests_per_window,
                    HEADER_REMAINING: 0,
                    HEADER_RESET: int(now + self.config.window_seconds),
                    HEADER_DAILY_LIMIT: self.config.daily_limit,
                    HEADER_DAILY_REMAINING: 0,
                    HEADER_DAILY_RESET: daily_reset_timestamp,
                }

                logger.warning(
                    f"Daily limit exceeded for key",
                    extra={
                        "api_key_prefix": api_key[:8] if len(api_key) > 8 else "short",
                        "daily_limit": self.config.daily_limit,
                        "daily_usage": state.daily_usage,
                    },
                )

                return False, headers

            # 3. Check per-minute rate limit
            state.timestamps = [
                ts for ts in state.timestamps if ts > window_start
            ]

            current_count = len(state.timestamps)
            limit = self.config.requests_per_window

            if current_count >= limit:
                # Per-minute rate limit exceeded
                reset_time = int(state.timestamps[0] + self.config.window_seconds)

                # Calculate daily reset time
                tomorrow_utc = datetime.now(timezone.utc).replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
                tomorrow_utc = tomorrow_utc.replace(day=tomorrow_utc.day + 1)
                daily_reset_timestamp = int(tomorrow_utc.timestamp())

                headers = {
                    HEADER_LIMIT: limit,
                    HEADER_REMAINING: 0,
                    HEADER_RESET: reset_time,
                    HEADER_DAILY_LIMIT: self.config.daily_limit,
                    HEADER_DAILY_REMAINING: self.config.daily_limit - state.daily_usage,
                    HEADER_DAILY_RESET: daily_reset_timestamp,
                }
                return False, headers

            # 4. Both limits passed - allow request and increment BOTH counters
            state.timestamps.append(now)
            state.daily_usage += 1

            remaining = limit - current_count - 1
            daily_remaining = self.config.daily_limit - state.daily_usage

            # Calculate daily reset time
            tomorrow_utc = datetime.now(timezone.utc).replace(
                hour=0, minute=0, second=0, microsecond=0
            )
            tomorrow_utc = tomorrow_utc.replace(day=tomorrow_utc.day + 1)
            daily_reset_timestamp = int(tomorrow_utc.timestamp())

            headers = {
                HEADER_LIMIT: limit,
                HEADER_REMAINING: max(0, remaining),
                HEADER_RESET: int(now + self.config.window_seconds),
                HEADER_DAILY_LIMIT: self.config.daily_limit,
                HEADER_DAILY_REMAINING: max(0, daily_remaining),
                HEADER_DAILY_RESET: daily_reset_timestamp,
            }
            return True, headers

    def clear_key(self, api_key: str) -> None:
        """Clear rate limit state for a key (test utility)."""
        with self._storage_lock:
            if api_key in self._storage:
                with self._storage[api_key].lock:
                    self._storage[api_key].timestamps.clear()
                    self._storage[api_key].daily_usage = 0
                    self._storage[api_key].last_reset_date = datetime.now(timezone.utc).date().isoformat()

    def clear_all(self) -> None:
        """Clear all rate limit state (test utility)."""
        with self._storage_lock:
            for state in self._storage.values():
                with state.lock:
                    state.timestamps.clear()
            self._storage.clear()


def require_rate_limit(
    request: Request,
    config: RateLimitConfig | None = None,
) -> dict[str, int]:
    """FastAPI dependency to enforce rate limiting.

    Phase 22 upgrade:
    - Keys by org_id (from request.state.org_id) when available.
    - Uses tier-based rate limits from TIER_RATE_LIMITS_PER_MINUTE.
    - Falls back to API key header + config rate limit in dev mode.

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

    limiter = RateLimiter(rate_config)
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
                "Retry-After": str(headers[HEADER_RESET] - int(time.monotonic())),
                **{k: str(v) for k, v in headers.items()},
            },
        )

    logger.debug("Rate limit check passed", extra={"rate_key": rate_key[:16]})
    return headers

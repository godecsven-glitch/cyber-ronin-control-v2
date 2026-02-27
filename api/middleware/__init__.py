"""API middleware layer for cross-cutting concerns."""

from api.middleware.auth import require_api_key
from api.middleware.rate_limit_redis import (
    RedisRateLimiter,
    RateLimitConfig,
    require_rate_limit,
)
from api.middleware.metrics import (
    PrometheusMiddleware,
    REQUEST_COUNT,
    REQUEST_DURATION,
    REQUESTS_IN_PROGRESS,
    CALL_SHEETS_CREATED,
    PROJECTS_CREATED,
    READINESS_CALCULATIONS,
    AUTH_ATTEMPTS,
    RATE_LIMIT_HITS,
    DAILY_CAP_HITS,
    get_metrics,
    increment_counter_safe,
)

# Keep backward compatibility: RateLimiter points to RedisRateLimiter
RateLimiter = RedisRateLimiter

__all__ = [
    "require_api_key",
    "RateLimiter",
    "RedisRateLimiter",
    "RateLimitConfig",
    "require_rate_limit",
    # Metrics
    "PrometheusMiddleware",
    "REQUEST_COUNT",
    "REQUEST_DURATION",
    "REQUESTS_IN_PROGRESS",
    "CALL_SHEETS_CREATED",
    "PROJECTS_CREATED",
    "READINESS_CALCULATIONS",
    "AUTH_ATTEMPTS",
    "RATE_LIMIT_HITS",
    "DAILY_CAP_HITS",
    "get_metrics",
    "increment_counter_safe",
]

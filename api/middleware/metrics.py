"""Prometheus metrics middleware and collectors for Cyber Ronin Control.

This module provides:
- HTTP request metrics (count, duration, errors)
- Business metrics (projects, call sheets, auth)
- Rate limiting metrics
- Custom metrics registration helpers
"""

import time
from typing import Callable

from fastapi import Request, Response
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
    REGISTRY,
)
from starlette.middleware.base import BaseHTTPMiddleware


# ============================================================================
# HTTP Request Metrics
# ============================================================================

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"],
)

REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

REQUESTS_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests currently being processed",
    ["method"],
)

# ============================================================================
# Business Metrics
# ============================================================================

# Project lifecycle
PROJECTS_CREATED = Counter(
    "projects_created_total",
    "Total number of projects created",
    ["org_tier"],
)

PROJECTS_CLOSED = Counter(
    "projects_closed_total",
    "Total number of projects closed",
    ["state"],
)

# Call sheet lifecycle
CALL_SHEETS_CREATED = Counter(
    "call_sheets_created_total",
    "Total number of call sheets created",
    ["status"],
)

CALL_SHEETS_PUBLISHED = Counter(
    "call_sheets_published_total",
    "Total number of call sheets published",
    ["org_tier"],
)

CALL_SHEETS_LOCKED = Counter(
    "call_sheets_locked_total",
    "Total number of call sheets locked",
)

# Readiness calculations
READINESS_CALCULATIONS = Counter(
    "readiness_calculations_total",
    "Total number of readiness calculations performed",
    ["trigger"],
)

# Authentication
AUTH_ATTEMPTS = Counter(
    "auth_attempts_total",
    "Total authentication attempts",
    ["method", "result"],
)

AUTH_REFRESH = Counter(
    "auth_refresh_total",
    "Total token refresh operations",
    ["result"],
)

# Rate limiting
RATE_LIMIT_HITS = Counter(
    "rate_limit_hits_total",
    "Total rate limit hits",
    ["tier", "limit_type"],
)

DAILY_CAP_HITS = Counter(
    "daily_cap_hits_total",
    "Total daily cap hits",
    ["tier"],
)

# Organization readiness
ORG_READINESS_CALCULATIONS = Counter(
    "org_readiness_calculations_total",
    "Total organization readiness calculations",
)

ALERTS_CREATED = Counter(
    "alerts_created_total",
    "Total alerts created",
    ["severity"],
)

ALERTS_ACKNOWLEDGED = Counter(
    "alerts_acknowledged_total",
    "Total alerts acknowledged",
)

# Document system
DOCUMENTS_RENDERED = Counter(
    "documents_rendered_total",
    "Total documents rendered",
    ["document_type"],
)

PDF_EXPORTS = Counter(
    "pdf_exports_total",
    "Total PDF exports",
)

# User documents
USER_DOCUMENTS_UPLOADED = Counter(
    "user_documents_uploaded_total",
    "Total user documents uploaded",
    ["category"],
)

USER_DOCUMENTS_VERIFIED = Counter(
    "user_documents_verified_total",
    "Total user documents verified",
)

# Audit events
AUDIT_EVENTS = Counter(
    "audit_events_total",
    "Total audit events logged",
    ["event_type"],
)


# ============================================================================
# Metrics Middleware
# ============================================================================

class PrometheusMiddleware(BaseHTTPMiddleware):
    """FastAPI middleware to collect Prometheus metrics for all requests."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        method = request.method
        path = request.url.path
        
        # Skip metrics endpoint itself to avoid recursion
        if path == "/metrics":
            return await call_next(request)
        
        # Track in-progress requests
        REQUESTS_IN_PROGRESS.labels(method=method).inc()
        
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status_code = str(response.status_code)
        except Exception:
            status_code = "500"
            raise
        finally:
            # Record duration
            duration = time.time() - start_time
            REQUEST_DURATION.labels(method=method, endpoint=path).observe(duration)
            
            # Record count
            REQUEST_COUNT.labels(
                method=method,
                endpoint=path,
                status_code=status_code,
            ).inc()
            
            # Decrement in-progress
            REQUESTS_IN_PROGRESS.labels(method=method).dec()
        
        return response


# ============================================================================
# Metrics Endpoint
# ============================================================================

def get_metrics() -> tuple[str, str]:
    """Generate Prometheus metrics output.
    
    Returns:
        Tuple of (metrics_content, content_type)
    """
    return generate_latest(REGISTRY), CONTENT_TYPE_LATEST


def increment_counter_safe(counter: Counter, labels: dict | None = None) -> None:
    """Safely increment a counter, handling any exceptions.
    
    Use this wrapper when metrics should not break business logic.
    """
    try:
        if labels:
            counter.labels(**labels).inc()
        else:
            counter.inc()
    except Exception:
        # Never let metrics errors break the application
        pass


# ============================================================================
# Decorator for tracking function calls
# ============================================================================

def track_duration(histogram: Histogram, labels: dict | None = None):
    """Decorator to track function execution duration.
    
    Example:
        @track_duration(REQUEST_DURATION, {"endpoint": "/api/projects"})
        async def create_project():
            ...
    """
    def decorator(func: Callable) -> Callable:
        async def async_wrapper(*args, **kwargs):
            start = time.time()
            try:
                return await func(*args, **kwargs)
            finally:
                duration = time.time() - start
                if labels:
                    histogram.labels(**labels).observe(duration)
                else:
                    histogram.observe(duration)
        
        def sync_wrapper(*args, **kwargs):
            start = time.time()
            try:
                return func(*args, **kwargs)
            finally:
                duration = time.time() - start
                if labels:
                    histogram.labels(**labels).observe(duration)
                else:
                    histogram.observe(duration)
        
        return async_wrapper if hasattr(func, "__await__") else sync_wrapper
    return decorator

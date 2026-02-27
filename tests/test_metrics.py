"""Tests for Prometheus metrics middleware and collectors."""

import pytest
from prometheus_client import REGISTRY

from api.middleware.metrics import (
    REQUEST_COUNT,
    REQUEST_DURATION,
    REQUESTS_IN_PROGRESS,
    PROJECTS_CREATED,
    CALL_SHEETS_CREATED,
    CALL_SHEETS_LOCKED,
    AUTH_ATTEMPTS,
    RATE_LIMIT_HITS,
    get_metrics,
    increment_counter_safe,
)


class TestMetricsBasics:
    """Basic tests for metrics that don't require FastAPI app."""
    
    def test_get_metrics_returns_valid_prometheus(self):
        """get_metrics returns valid Prometheus format."""
        content, content_type = get_metrics()
        
        assert isinstance(content, bytes)
        assert "text/plain" in content_type
        # Should be parseable text
        text = content.decode("utf-8")
        assert "# HELP" in text or "# TYPE" in text or "http" in text
    
    def test_increment_counter_safe_succeeds(self):
        """increment_counter_safe increments without errors."""
        # Should not raise
        increment_counter_safe(PROJECTS_CREATED, {"org_tier": "free"})
    
    def test_increment_counter_safe_no_labels(self):
        """increment_counter_safe works without labels."""
        # Should not raise
        increment_counter_safe(CALL_SHEETS_LOCKED)
    
    def test_increment_counter_safe_handles_errors(self):
        """increment_counter_safe handles invalid labels gracefully."""
        # Invalid label should not raise, just be caught internally
        increment_counter_safe(PROJECTS_CREATED, {"invalid_label": "value"})


class TestBusinessMetrics:
    """Tests for business-specific metrics."""
    
    def test_projects_created_counter(self):
        """Projects created counter can be incremented."""
        initial = PROJECTS_CREATED.labels(org_tier="pro")._value.get()
        
        PROJECTS_CREATED.labels(org_tier="pro").inc()
        
        new_value = PROJECTS_CREATED.labels(org_tier="pro")._value.get()
        assert new_value == initial + 1
    
    def test_call_sheets_created_counter(self):
        """Call sheets created counter can be incremented."""
        initial = CALL_SHEETS_CREATED.labels(status="draft")._value.get()
        
        CALL_SHEETS_CREATED.labels(status="draft").inc()
        
        new_value = CALL_SHEETS_CREATED.labels(status="draft")._value.get()
        assert new_value == initial + 1
    
    def test_call_sheets_locked_counter(self):
        """Call sheets locked counter can be incremented."""
        initial = CALL_SHEETS_LOCKED._value.get()
        
        CALL_SHEETS_LOCKED.inc()
        
        new_value = CALL_SHEETS_LOCKED._value.get()
        assert new_value == initial + 1
    
    def test_auth_attempts_counter(self):
        """Auth attempts counter tracks success/failure."""
        initial_success = AUTH_ATTEMPTS.labels(
            method="password", result="success"
        )._value.get()
        initial_failure = AUTH_ATTEMPTS.labels(
            method="password", result="failure"
        )._value.get()
        
        AUTH_ATTEMPTS.labels(method="password", result="success").inc()
        AUTH_ATTEMPTS.labels(method="password", result="failure").inc()
        
        assert AUTH_ATTEMPTS.labels(
            method="password", result="success"
        )._value.get() == initial_success + 1
        assert AUTH_ATTEMPTS.labels(
            method="password", result="failure"
        )._value.get() == initial_failure + 1


class TestHTTPMetrics:
    """Tests for HTTP request metrics."""
    
    def test_request_count_exists(self):
        """Request counter metric exists."""
        # Should be able to access labels
        counter = REQUEST_COUNT.labels(method="GET", endpoint="/health", status_code="200")
        assert counter is not None
    
    def test_request_duration_exists(self):
        """Request duration histogram exists."""
        histogram = REQUEST_DURATION.labels(method="GET", endpoint="/health")
        assert histogram is not None
    
    def test_requests_in_progress_exists(self):
        """In-progress gauge exists."""
        gauge = REQUESTS_IN_PROGRESS.labels(method="GET")
        assert gauge is not None
    
    def test_rate_limit_hits_counter(self):
        """Rate limit hits counter can be incremented."""
        initial = RATE_LIMIT_HITS.labels(tier="free", limit_type="per_minute")._value.get()
        
        RATE_LIMIT_HITS.labels(tier="free", limit_type="per_minute").inc()
        
        new_value = RATE_LIMIT_HITS.labels(tier="free", limit_type="per_minute")._value.get()
        assert new_value == initial + 1


class TestMetricsInRegistry:
    """Tests that metrics are properly registered."""
    
    def test_request_count_in_registry(self):
        """Request count metric is in the registry."""
        names = [c.name for c in REGISTRY.collect()]
        # Prometheus client may add _total suffix or not depending on version
        assert "http_requests" in names or "http_requests_total" in names
    
    def test_request_duration_in_registry(self):
        """Request duration metric is in the registry."""
        names = [c.name for c in REGISTRY.collect()]
        assert "http_request_duration_seconds" in names
    
    def test_projects_created_in_registry(self):
        """Projects created metric is in the registry."""
        names = [c.name for c in REGISTRY.collect()]
        assert "projects_created" in names or "projects_created_total" in names
    
    def test_call_sheets_created_in_registry(self):
        """Call sheets created metric is in the registry."""
        names = [c.name for c in REGISTRY.collect()]
        assert "call_sheets_created" in names or "call_sheets_created_total" in names

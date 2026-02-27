"""Tests for request ID middleware."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient

# Must set environment before importing app
os.environ.setdefault("ENVIRONMENT", "development")

from api.main import app  # noqa: E402

client = TestClient(app)


class TestRequestIdMiddleware:
    """Test X-Request-ID middleware."""

    def test_generates_request_id_when_missing(self):
        """Middleware generates request ID when header not present."""
        response = client.get("/health")

        assert response.status_code == 200
        assert "X-Request-ID" in response.headers

        # Should be a valid UUID
        request_id = response.headers["X-Request-ID"]
        assert len(request_id) == 36  # UUID length
        uuid.UUID(request_id)  # Validates format

    def test_reuses_provided_request_id(self):
        """Middleware reuses request ID when provided in header."""
        provided_id = "test-request-id-12345"

        response = client.get(
            "/health",
            headers={"X-Request-ID": provided_id}
        )

        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == provided_id

    def test_different_requests_get_different_ids(self):
        """Each request gets unique ID."""
        response1 = client.get("/health")
        response2 = client.get("/health")

        id1 = response1.headers["X-Request-ID"]
        id2 = response2.headers["X-Request-ID"]

        assert id1 != id2

    def test_request_id_on_all_endpoints(self):
        """Request ID present on all responses."""
        endpoints = [
            "/health",
            "/ready",
            "/config",
        ]

        for endpoint in endpoints:
            response = client.get(endpoint)
            assert "X-Request-ID" in response.headers, f"Missing X-Request-ID on {endpoint}"

    def test_request_id_in_error_responses(self):
        """Request ID present even on error responses."""
        response = client.get("/nonexistent")

        assert response.status_code == 404
        assert "X-Request-ID" in response.headers

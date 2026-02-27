"""Shared test fixtures for Cyber Ronin Control."""

import pytest


@pytest.fixture(autouse=True)
def setup_test_config(monkeypatch):
    """
    Auto-used fixture to initialize config for all tests.

    Sets default test environment variables and initializes config.
    Individual tests can override with their own monkeypatch calls.
    """
    # Set default test environment variables
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")
    monkeypatch.setenv("MISSION_REPOSITORY_BACKEND", "memory")
    monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "60")
    monkeypatch.setenv("DAILY_MISSION_LIMIT", "1000")
    monkeypatch.setenv("MISSION_TIMEOUT_SECONDS", "30")
    # Phase 22: GCP / Secret Manager (safe test defaults — no real GCP calls in dev)
    monkeypatch.delenv("GCP_PROJECT_ID", raising=False)
    monkeypatch.delenv("SECRET_MANAGER_SECRET_NAME", raising=False)
    # Phase 23A: JWT (test-only secret — never used in production)
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret-for-unit-tests-only")

    # Initialize config (will be reset before each test)
    from core.config import initialize_config, reset_config

    reset_config()  # Clear any previous config
    initialize_config()

    yield

    # Cleanup after test
    reset_config()

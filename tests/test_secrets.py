"""Tests for core/secrets.py — GCP Secret Manager integration.

Three cases:
1. Non-production environments → no-op (Secret Manager never contacted).
2. Production with missing GCP_PROJECT_ID → sys.exit(1).
3. Production with mocked GCP → os.environ populated from secret payload.
"""

import os
from unittest.mock import patch

import pytest


class TestSecretsDevNoop:
    """In non-production environments, load_secrets() is a no-op."""

    def test_development_skips_secret_manager(self, monkeypatch):
        """ENVIRONMENT=development → _fetch_secret is never called."""
        monkeypatch.setenv("ENVIRONMENT", "development")
        monkeypatch.delenv("GCP_PROJECT_ID", raising=False)

        from core.secrets import load_secrets

        with patch("core.secrets._fetch_secret") as mock_fetch:
            load_secrets()
            mock_fetch.assert_not_called()

    def test_staging_skips_secret_manager(self, monkeypatch):
        """ENVIRONMENT=staging → _fetch_secret is never called."""
        monkeypatch.setenv("ENVIRONMENT", "staging")
        monkeypatch.delenv("GCP_PROJECT_ID", raising=False)

        from core.secrets import load_secrets

        with patch("core.secrets._fetch_secret") as mock_fetch:
            load_secrets()
            mock_fetch.assert_not_called()


class TestSecretsProdMissingConfig:
    """In production, missing GCP_PROJECT_ID triggers sys.exit(1)."""

    def test_production_missing_gcp_project_id_exits(self, monkeypatch):
        """GCP_PROJECT_ID unset in production → sys.exit(1)."""
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.delenv("GCP_PROJECT_ID", raising=False)

        from core.secrets import load_secrets

        with pytest.raises(SystemExit) as exc_info:
            load_secrets()

        assert exc_info.value.code == 1


class TestSecretsProductionSuccess:
    """In production with a mocked GCP client, secrets are injected into os.environ."""

    def test_production_success_populates_environ(self, monkeypatch):
        """load_secrets() injects secret values into os.environ on success."""
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("GCP_PROJECT_ID", "test-project")
        monkeypatch.setenv("SECRET_MANAGER_SECRET_NAME", "test-secret")

        # Remove required keys so we can verify they were injected by load_secrets()
        monkeypatch.delenv("CYBER_RONIN_API_KEY", raising=False)
        monkeypatch.delenv("DATABASE_URL", raising=False)

        secret_payload = {
            "CYBER_RONIN_API_KEY": "cr_live_test_key",
            "DATABASE_URL": "postgresql://prod:pass@host:5432/db",
            "ANTHROPIC_API_KEY": "sk-ant-prod-key",
        }

        from core.secrets import load_secrets

        with patch("core.secrets._fetch_secret", return_value=secret_payload):
            load_secrets()

        assert os.environ.get("CYBER_RONIN_API_KEY") == "cr_live_test_key"
        assert os.environ.get("DATABASE_URL") == "postgresql://prod:pass@host:5432/db"
        assert os.environ.get("ANTHROPIC_API_KEY") == "sk-ant-prod-key"

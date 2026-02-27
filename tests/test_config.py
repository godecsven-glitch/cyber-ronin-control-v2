"""Tests for configuration validation."""

import os

import pytest

from core.config import Config, ConfigurationError, initialize_config


class TestConfigValidation:
    """Test configuration validation."""

    def test_valid_development_config(self, monkeypatch):
        """Valid development configuration loads successfully."""
        monkeypatch.setenv("ENVIRONMENT", "development")
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "")
        monkeypatch.setenv("MISSION_REPOSITORY_BACKEND", "memory")

        config = Config.from_env()

        assert config.environment == "development"
        assert config.repository_backend == "memory"
        assert config.is_production() is False

    def test_valid_production_config(self, monkeypatch):
        """Valid production configuration loads successfully."""
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "secret-key")
        monkeypatch.setenv("MISSION_REPOSITORY_BACKEND", "firestore")
        monkeypatch.setenv("FIRESTORE_PROJECT_ID", "my-project")
        monkeypatch.setenv("GCP_PROJECT_ID", "my-project")  # Required in production (Phase 22)

        config = Config.from_env()

        assert config.environment == "production"
        assert config.repository_backend == "firestore"
        assert config.firestore_project_id == "my-project"
        assert config.is_production() is True
        assert config.has_api_key() is True

    def test_invalid_environment(self, monkeypatch):
        """Invalid environment raises ConfigurationError."""
        monkeypatch.setenv("ENVIRONMENT", "invalid_env")  # "staging" is now valid (Phase 22)

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "Invalid ENVIRONMENT" in str(exc_info.value)

    def test_production_requires_api_key(self, monkeypatch):
        """Production environment requires API key."""
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.delenv("CYBER_RONIN_API_KEY", raising=False)

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "CYBER_RONIN_API_KEY is required in production" in str(exc_info.value)

    def test_invalid_repository_backend(self, monkeypatch):
        """Invalid repository backend raises ConfigurationError."""
        monkeypatch.setenv("MISSION_REPOSITORY_BACKEND", "redis")

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "Invalid MISSION_REPOSITORY_BACKEND" in str(exc_info.value)

    def test_firestore_requires_project_id(self, monkeypatch):
        """Firestore backend requires project ID."""
        monkeypatch.setenv("MISSION_REPOSITORY_BACKEND", "firestore")
        monkeypatch.delenv("FIRESTORE_PROJECT_ID", raising=False)

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "FIRESTORE_PROJECT_ID is required" in str(exc_info.value)

    def test_invalid_rate_limit(self, monkeypatch):
        """Invalid rate limit raises ConfigurationError."""
        monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "not-a-number")

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "Invalid RATE_LIMIT_PER_MINUTE" in str(exc_info.value)

    def test_negative_rate_limit(self, monkeypatch):
        """Negative rate limit raises ConfigurationError."""
        monkeypatch.setenv("RATE_LIMIT_PER_MINUTE", "-1")

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "Invalid RATE_LIMIT_PER_MINUTE" in str(exc_info.value)

    def test_invalid_log_level(self, monkeypatch):
        """Invalid log level raises ConfigurationError."""
        monkeypatch.setenv("LOG_LEVEL", "verbose")

        with pytest.raises(ConfigurationError) as exc_info:
            Config.from_env()

        assert "Invalid LOG_LEVEL" in str(exc_info.value)

    def test_default_values(self, monkeypatch):
        """Default values are set correctly."""
        # Clear all optional env vars
        for var in [
            "RATE_LIMIT_PER_MINUTE",
            "MISSION_REPOSITORY_BACKEND",
            "LOG_LEVEL",
            "STRUCTURED_LOGGING",
        ]:
            monkeypatch.delenv(var, raising=False)

        monkeypatch.setenv("ENVIRONMENT", "development")

        config = Config.from_env()

        assert config.rate_limit_per_minute == 60
        assert config.repository_backend == "memory"
        assert config.log_level == "info"
        assert config.structured_logging is False

    def test_structured_logging_auto_enabled_in_production(self, monkeypatch):
        """Structured logging is auto-enabled in production."""
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "secret")
        monkeypatch.setenv("STRUCTURED_LOGGING", "false")  # Explicitly disabled
        monkeypatch.setenv("GCP_PROJECT_ID", "my-project")  # Required in production (Phase 22)

        config = Config.from_env()

        assert config.structured_logging is True  # Auto-enabled


class TestConfigImmutability:
    """Test that Config is immutable."""

    def test_config_is_frozen(self, monkeypatch):
        """Config dataclass is frozen (immutable)."""
        monkeypatch.setenv("ENVIRONMENT", "development")

        config = Config.from_env()

        with pytest.raises(AttributeError):
            config.environment = "production"


class TestInitializeConfig:
    """Test initialize_config function."""

    def test_initialize_config_sets_global(self, monkeypatch):
        """initialize_config sets global config."""
        monkeypatch.setenv("ENVIRONMENT", "development")

        # Clear any existing config
        import core.config
        core.config._config = None

        config = initialize_config()

        assert config is not None
        assert core.config.get_config() is config

    def test_get_config_without_initialization_raises(self):
        """get_config raises if not initialized."""
        import core.config
        core.config._config = None

        with pytest.raises(RuntimeError) as exc_info:
            core.config.get_config()

        assert "Configuration not initialized" in str(exc_info.value)

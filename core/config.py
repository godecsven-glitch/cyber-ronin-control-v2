"""Configuration validation and management.

Fail-fast configuration validation at startup.
No partial failures in production.
"""

import logging
import os
from dataclasses import dataclass
from typing import Literal

logger = logging.getLogger(__name__)

# Environment variable names
API_KEY_ENV_VAR = "CYBER_RONIN_API_KEY"


class ConfigurationError(Exception):
    """Raised when configuration is invalid."""

    pass


@dataclass(frozen=True)
class Config:
    """
    Application configuration with validation.

    Immutable to prevent runtime mutation.
    All validation happens at startup.
    """

    # Environment
    environment: Literal["development", "staging", "production"]

    # API Security
    api_key: str | None

    # Rate Limiting
    rate_limit_per_minute: int
    daily_mission_limit: int

    # Mission Execution
    mission_timeout_seconds: int

    # Persistence
    repository_backend: Literal["memory", "firestore"]
    firestore_project_id: str | None

    # LLM
    anthropic_api_key: str | None

    # Logging
    log_level: str
    structured_logging: bool

    # GCP / Secret Manager (Phase 22)
    gcp_project_id: str | None
    secret_manager_secret_name: str | None

    # JWT (Phase 23A — Identity Layer)
    jwt_secret: str | None
    jwt_access_token_expire_minutes: int
    jwt_refresh_token_expire_days: int

    # Google OAuth (Phase 23A — optional; feature disabled if not set)
    google_client_id: str | None
    google_client_secret: str | None
    google_redirect_uri: str

    # Redis (Phase 25 — distributed rate limiting)
    redis_url: str | None
    redis_rate_limit_db: int
    redis_connect_timeout: float
    redis_socket_timeout: float

    @classmethod
    def from_env(cls) -> "Config":
        """
        Load and validate configuration from environment variables.

        Raises:
            ConfigurationError: If configuration is invalid
        """
        # Environment
        environment = os.environ.get("ENVIRONMENT", "development").lower()
        if environment not in ("development", "staging", "production"):
            raise ConfigurationError(
                f"Invalid ENVIRONMENT: {environment}. "
                "Must be 'development', 'staging', or 'production'"
            )

        # API Key (required in production and staging)
        api_key = os.environ.get("CYBER_RONIN_API_KEY")
        if environment in ("production", "staging") and not api_key:
            raise ConfigurationError(
                "CYBER_RONIN_API_KEY is required in production/staging environment"
            )

        # Rate Limiting
        try:
            rate_limit_per_minute = int(
                os.environ.get("RATE_LIMIT_PER_MINUTE", "60")
            )
            if rate_limit_per_minute < 1:
                raise ValueError("Must be positive")
        except ValueError as e:
            raise ConfigurationError(
                f"Invalid RATE_LIMIT_PER_MINUTE: {e}"
            )

        # Daily Mission Limit (economic guardrail)
        try:
            daily_mission_limit = int(
                os.environ.get("DAILY_MISSION_LIMIT", "1000")
            )
            if daily_mission_limit < 1:
                raise ValueError("Must be positive")
        except ValueError as e:
            raise ConfigurationError(
                f"Invalid DAILY_MISSION_LIMIT: {e}"
            )

        # Mission Timeout (with hard ceiling)
        try:
            mission_timeout_seconds = int(
                os.environ.get("MISSION_TIMEOUT_SECONDS", "30")
            )
            if mission_timeout_seconds < 1:
                raise ValueError("Must be positive")
            # Hard ceiling: 300 seconds (5 minutes)
            mission_timeout_seconds = min(mission_timeout_seconds, 300)
        except ValueError as e:
            raise ConfigurationError(
                f"Invalid MISSION_TIMEOUT_SECONDS: {e}"
            )

        # Persistence Backend
        repository_backend = os.environ.get("MISSION_REPOSITORY_BACKEND", "memory")
        if repository_backend not in ("memory", "firestore"):
            raise ConfigurationError(
                f"Invalid MISSION_REPOSITORY_BACKEND: {repository_backend}. "
                "Must be 'memory' or 'firestore'"
            )

        # Firestore validation
        firestore_project_id = os.environ.get("FIRESTORE_PROJECT_ID")
        if repository_backend == "firestore":
            if not firestore_project_id:
                raise ConfigurationError(
                    "FIRESTORE_PROJECT_ID is required when "
                    "MISSION_REPOSITORY_BACKEND=firestore"
                )

        # LLM
        anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY")

        # Logging
        log_level = os.environ.get("LOG_LEVEL", "info").lower()
        if log_level not in ("debug", "info", "warning", "error"):
            raise ConfigurationError(
                f"Invalid LOG_LEVEL: {log_level}. "
                "Must be 'debug', 'info', 'warning', or 'error'"
            )

        structured_logging = os.environ.get("STRUCTURED_LOGGING", "false").lower() == "true"
        # Auto-enable structured logging in production and staging
        if environment in ("production", "staging"):
            structured_logging = True

        # GCP / Secret Manager
        gcp_project_id = os.environ.get("GCP_PROJECT_ID")
        secret_manager_secret_name = os.environ.get(
            "SECRET_MANAGER_SECRET_NAME", "cyber-ronin-secrets"
        )
        if environment == "production" and not gcp_project_id:
            raise ConfigurationError(
                "GCP_PROJECT_ID is required in production environment"
            )

        # JWT (Phase 23A)
        jwt_secret = os.environ.get("JWT_SECRET")
        if environment in ("production", "staging") and not jwt_secret:
            raise ConfigurationError(
                "JWT_SECRET is required in production/staging environment"
            )

        try:
            jwt_access_token_expire_minutes = int(
                os.environ.get("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "15")
            )
            if jwt_access_token_expire_minutes < 1:
                raise ValueError("Must be positive")
        except ValueError as e:
            raise ConfigurationError(f"Invalid JWT_ACCESS_TOKEN_EXPIRE_MINUTES: {e}")

        try:
            jwt_refresh_token_expire_days = int(
                os.environ.get("JWT_REFRESH_TOKEN_EXPIRE_DAYS", "7")
            )
            if jwt_refresh_token_expire_days < 1:
                raise ValueError("Must be positive")
        except ValueError as e:
            raise ConfigurationError(f"Invalid JWT_REFRESH_TOKEN_EXPIRE_DAYS: {e}")

        # Google OAuth (optional — feature disabled when not set)
        google_client_id = os.environ.get("GOOGLE_CLIENT_ID")
        google_client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
        google_redirect_uri = os.environ.get(
            "GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback"
        )

        # Redis configuration (optional — graceful fallback to memory if not set)
        redis_url = os.environ.get("REDIS_URL")
        try:
            redis_rate_limit_db = int(os.environ.get("REDIS_RATE_LIMIT_DB", "1"))
        except ValueError as e:
            raise ConfigurationError(f"Invalid REDIS_RATE_LIMIT_DB: {e}")

        try:
            redis_connect_timeout = float(os.environ.get("REDIS_CONNECT_TIMEOUT", "2.0"))
            if redis_connect_timeout < 0.1:
                raise ValueError("Must be at least 0.1")
        except ValueError as e:
            raise ConfigurationError(f"Invalid REDIS_CONNECT_TIMEOUT: {e}")

        try:
            redis_socket_timeout = float(os.environ.get("REDIS_SOCKET_TIMEOUT", "2.0"))
            if redis_socket_timeout < 0.1:
                raise ValueError("Must be at least 0.1")
        except ValueError as e:
            raise ConfigurationError(f"Invalid REDIS_SOCKET_TIMEOUT: {e}")

        config = cls(
            environment=environment,
            api_key=api_key,
            rate_limit_per_minute=rate_limit_per_minute,
            daily_mission_limit=daily_mission_limit,
            mission_timeout_seconds=mission_timeout_seconds,
            repository_backend=repository_backend,
            firestore_project_id=firestore_project_id,
            anthropic_api_key=anthropic_api_key,
            log_level=log_level,
            structured_logging=structured_logging,
            gcp_project_id=gcp_project_id,
            secret_manager_secret_name=secret_manager_secret_name,
            jwt_secret=jwt_secret,
            jwt_access_token_expire_minutes=jwt_access_token_expire_minutes,
            jwt_refresh_token_expire_days=jwt_refresh_token_expire_days,
            google_client_id=google_client_id,
            google_client_secret=google_client_secret,
            google_redirect_uri=google_redirect_uri,
            redis_url=redis_url,
            redis_rate_limit_db=redis_rate_limit_db,
            redis_connect_timeout=redis_connect_timeout,
            redis_socket_timeout=redis_socket_timeout,
        )

        # Log successful config load (without secrets)
        logger.info(
            "Configuration loaded",
            extra={
                "environment": config.environment,
                "repository_backend": config.repository_backend,
                "rate_limit_per_minute": config.rate_limit_per_minute,
                "daily_mission_limit": config.daily_mission_limit,
                "structured_logging": config.structured_logging,
                "redis_enabled": config.redis_url is not None,
            },
        )

        return config

    def is_production(self) -> bool:
        """Check if running in production environment (not staging, not development)."""
        return self.environment == "production"

    def is_production_like(self) -> bool:
        """Check if running in production or staging (both require full hardening)."""
        return self.environment in ("production", "staging")

    def has_api_key(self) -> bool:
        """Check if API key is configured."""
        return self.api_key is not None and len(self.api_key) > 0

    def has_jwt_secret(self) -> bool:
        """Check if JWT secret is configured."""
        return self.jwt_secret is not None and len(self.jwt_secret) > 0

    def google_oauth_enabled(self) -> bool:
        """Check if Google OAuth is configured."""
        return bool(self.google_client_id and self.google_client_secret)


def validate_configuration() -> Config:
    """
    Validate configuration at startup.

    Returns:
        Validated Config instance

    Raises:
        ConfigurationError: If configuration is invalid
    """
    return Config.from_env()


# Global config instance (set at startup)
_config: Config | None = None


def get_config() -> Config:
    """Get the global configuration instance."""
    if _config is None:
        raise RuntimeError("Configuration not initialized. Call initialize_config() first.")
    return _config


def initialize_config() -> Config:
    """Initialize global configuration."""
    global _config
    _config = validate_configuration()
    return _config


def reset_config() -> None:
    """Reset global configuration (for testing only)."""
    global _config
    _config = None

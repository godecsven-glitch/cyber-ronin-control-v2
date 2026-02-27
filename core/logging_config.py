"""Structured logging configuration for production.

JSON structured logs with correlation ID and mission context.
Cloud Run compatible.
"""

import json
import logging
import sys
from typing import Any

from pythonjsonlogger import jsonlogger


class CorrelationIdFilter(logging.Filter):
    """Add correlation ID to log records."""

    def __init__(self) -> None:
        super().__init__()
        self._correlation_id: str | None = None

    def filter(self, record: logging.LogRecord) -> bool:
        """Add correlation_id to log record."""
        # Try to get from context var if available, else None
        record.correlation_id = getattr(record, "correlation_id", None) or "unknown"
        return True


class MissionContextFilter(logging.Filter):
    """Add mission context to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Add mission_id to log record if available."""
        record.mission_id = getattr(record, "mission_id", None) or "none"
        return True


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logging."""

    def add_fields(
        self,
        log_record: dict[str, Any],
        record: logging.LogRecord,
        message_dict: dict[str, Any],
    ) -> None:
        """Add custom fields to log record."""
        super().add_fields(log_record, record, message_dict)

        # Standard fields
        log_record["timestamp"] = record.created
        log_record["severity"] = record.levelname
        log_record["logger"] = record.name
        log_record["source"] = f"{record.pathname}:{record.lineno}"

        # Correlation and context
        log_record["correlation_id"] = getattr(record, "correlation_id", "unknown")
        log_record["mission_id"] = getattr(record, "mission_id", "none")

        # Cloud Run specific fields
        log_record["service"] = "cyber-ronin-control"

        # Remove sensitive fields
        for key in list(log_record.keys()):
            if any(s in key.lower() for s in ["key", "token", "secret", "password"]):
                log_record[key] = "[REDACTED]"


def setup_logging(
    log_level: str = "info",
    structured: bool = True,
) -> None:
    """
    Setup application logging.

    Args:
        log_level: Minimum log level (debug, info, warning, error)
        structured: Use JSON structured logging (recommended for production)
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))

    # Clear existing handlers
    root_logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))

    # Add filters
    console_handler.addFilter(CorrelationIdFilter())
    console_handler.addFilter(MissionContextFilter())

    if structured:
        # JSON formatter for production
        formatter = CustomJsonFormatter(
            "%(timestamp)s %(severity)s %(name)s %(message)s "
            "%(correlation_id)s %(mission_id)s"
        )
    else:
        # Human-readable for development
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - "
            "[%(correlation_id)s] [%(mission_id)s] - %(message)s"
        )

    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Reduce noise from third-party libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


class LogContext:
    """Context manager for adding correlation/mission context to logs."""

    def __init__(
        self,
        logger: logging.Logger,
        correlation_id: str | None = None,
        mission_id: str | None = None,
    ):
        self.logger = logger
        self.correlation_id = correlation_id
        self.mission_id = mission_id
        self._adapter: logging.LoggerAdapter | None = None

    def __enter__(self) -> logging.LoggerAdapter:
        """Enter context with adapted logger."""
        extra = {}
        if self.correlation_id:
            extra["correlation_id"] = self.correlation_id
        if self.mission_id:
            extra["mission_id"] = self.mission_id

        self._adapter = logging.LoggerAdapter(self.logger, extra)
        return self._adapter

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context."""
        pass


def get_correlation_id_logger(
    logger: logging.Logger,
    correlation_id: str,
) -> logging.LoggerAdapter:
    """Get logger with correlation ID context."""
    return logging.LoggerAdapter(logger, {"correlation_id": correlation_id})


def get_mission_logger(
    logger: logging.Logger,
    mission_id: str,
) -> logging.LoggerAdapter:
    """Get logger with mission ID context."""
    return logging.LoggerAdapter(logger, {"mission_id": mission_id})

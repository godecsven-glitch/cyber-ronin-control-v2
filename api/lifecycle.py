"""Application lifecycle management.

Graceful shutdown, startup initialization, and health checks.
"""

import asyncio
import logging
import signal
import sys
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI

from core.config import ConfigurationError, initialize_config
from core.logging_config import setup_logging

logger = logging.getLogger(__name__)

# Global state for lifecycle management
_lifecycle_state: dict[str, Any] = {
    "shutting_down": False,
    "startup_complete": False,
    "active_requests": 0,
}


class LifecycleManager:
    """
    Manages application lifecycle events.

    Handles:
    - Startup initialization
    - Graceful shutdown
    - Signal handling
    - Active request tracking
    """

    def __init__(self, app: FastAPI):
        self.app = app
        self.shutdown_event = asyncio.Event()

    async def startup(self) -> None:
        """Application startup sequence."""
        logger.info("Application startup initiated")

        try:
            # Step 1: Load secrets from GCP Secret Manager (production only).
            # Must run before initialize_config() and before any DB imports
            # so that DATABASE_URL and API keys are in os.environ first.
            from core.secrets import load_secrets
            load_secrets()

            # Step 2: Initialize configuration
            config = initialize_config()
            setup_logging(
                log_level=config.log_level,
                structured=config.structured_logging,
            )

            logger.info(
                "Configuration initialized",
                extra={
                    "environment": config.environment,
                    "repository_backend": config.repository_backend,
                },
            )

            # Step 3: Bootstrap database (ENUMs + tables or Alembic migrations).
            # Uses SQLite by default if DATABASE_URL is not set (development mode).
            import os as _os
            from database.bootstrap import ensure_database_ready
            ensure_database_ready()

            # Mark startup complete
            _lifecycle_state["startup_complete"] = True
            logger.info("Application startup complete")

        except ConfigurationError as e:
            logger.critical(f"Configuration error during startup: {e}")
            sys.exit(1)
        except Exception as e:
            logger.critical(f"Unexpected error during startup: {e}")
            sys.exit(1)

    async def shutdown(self) -> None:
        """Application shutdown sequence."""
        logger.info("Application shutdown initiated")
        _lifecycle_state["shutting_down"] = True

        # Wait for active requests to complete (with timeout)
        shutdown_timeout = 30  # seconds
        start_time = asyncio.get_event_loop().time()

        while _lifecycle_state["active_requests"] > 0:
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > shutdown_timeout:
                logger.warning(
                    f"Shutdown timeout reached with "
                    f"{_lifecycle_state['active_requests']} active requests"
                )
                break

            logger.info(
                f"Waiting for {_lifecycle_state['active_requests']} "
                f"active requests to complete..."
            )
            await asyncio.sleep(1)

        logger.info("Application shutdown complete")
        self.shutdown_event.set()

    def setup_signal_handlers(self) -> None:
        """Setup OS signal handlers for graceful shutdown."""
        def signal_handler(sig: int, frame: Any) -> None:
            logger.info(f"Received signal {sig}, initiating graceful shutdown")
            asyncio.create_task(self.shutdown())

        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)


def get_lifecycle_state() -> dict[str, Any]:
    """Get current lifecycle state."""
    return _lifecycle_state.copy()


def is_shutting_down() -> bool:
    """Check if application is shutting down."""
    return _lifecycle_state["shutting_down"]


def is_ready() -> bool:
    """Check if application is ready to serve requests."""
    return _lifecycle_state["startup_complete"] and not _lifecycle_state["shutting_down"]


@asynccontextmanager
async def track_active_request():
    """Context manager to track active requests."""
    _lifecycle_state["active_requests"] += 1
    try:
        yield
    finally:
        _lifecycle_state["active_requests"] -= 1


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager.

    Usage:
        app = FastAPI(lifespan=lifespan)
    """
    manager = LifecycleManager(app)
    manager.setup_signal_handlers()

    await manager.startup()
    yield
    await manager.shutdown()

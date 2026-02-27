"""Execution timeout guard for mission operations.

Prevents unbounded execution time.
Cloud Run bills by time — this prevents money leaks.
"""

import asyncio
import logging
from concurrent.futures import TimeoutError as FutureTimeoutError
from functools import wraps
from typing import Any, Callable, TypeVar

from fastapi import HTTPException, Request, status

from core.config import get_config

logger = logging.getLogger(__name__)

# Default timeout (can be overridden via env)
DEFAULT_MISSION_TIMEOUT_SECONDS = 30
MAX_MISSION_TIMEOUT_SECONDS = 300  # 5 minute hard limit

T = TypeVar("T")


class MissionTimeoutError(Exception):
    """Raised when mission execution exceeds timeout."""

    pass


def get_mission_timeout() -> int:
    """Get mission timeout from config."""
    try:
        config = get_config()
        return config.mission_timeout_seconds
    except Exception:
        return DEFAULT_MISSION_TIMEOUT_SECONDS


def with_timeout(timeout_seconds: int | None = None):
    """
    Decorator to add timeout to async functions.

    Usage:
        @with_timeout(timeout_seconds=30)
        async def execute_mission(...) -> MissionResponse:
            ...
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            actual_timeout = timeout_seconds or get_mission_timeout()

            try:
                return await asyncio.wait_for(
                    func(*args, **kwargs),
                    timeout=actual_timeout,
                )
            except asyncio.TimeoutError:
                logger.error(
                    f"Mission execution timed out after {actual_timeout}s",
                    extra={"timeout_seconds": actual_timeout},
                )
                raise MissionTimeoutError(
                    f"Mission execution exceeded {actual_timeout} seconds"
                )

        return wrapper
    return decorator


def check_mission_timeout(request: Request) -> None:
    """
    FastAPI dependency to inject timeout info into request state.

    Usage:
        @router.post("/missions")
        def execute_mission(
            request: Request,
            timeout_info: None = Depends(check_mission_timeout),
        ):
            timeout_seconds = request.state.mission_timeout
            ...
    """
    timeout = get_mission_timeout()
    request.state.mission_timeout = timeout


async def execute_with_timeout(
    coro: Callable[..., T],
    *args: Any,
    timeout_seconds: int | None = None,
    **kwargs: Any,
) -> T:
    """
    Execute coroutine with timeout.

    Args:
        coro: Async function to execute
        args: Positional arguments
        timeout_seconds: Timeout (uses default if None)
        kwargs: Keyword arguments

    Returns:
        Coroutine result

    Raises:
        MissionTimeoutError: If execution exceeds timeout
    """
    actual_timeout = timeout_seconds or get_mission_timeout()

    try:
        return await asyncio.wait_for(
            coro(*args, **kwargs),
            timeout=actual_timeout,
        )
    except asyncio.TimeoutError:
        logger.error(
            f"Operation timed out after {actual_timeout}s",
            extra={"timeout_seconds": actual_timeout},
        )
        raise MissionTimeoutError(
            f"Operation exceeded {actual_timeout} seconds"
        )

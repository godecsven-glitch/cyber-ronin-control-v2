"""Global exception boundary for production resilience.

Catches unhandled exceptions, logs structured errors, returns sanitized responses.
Never leaks stack traces or internal details.
"""

import logging
import traceback
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse

from api.middleware.request_id import get_request_id

logger = logging.getLogger(__name__)


class ExceptionHandler:
    """
    Global exception handler for operational resilience.

    Responsibilities:
    - Catch unhandled exceptions
    - Log structured error with context
    - Return sanitized 500 response
    - Never leak stack traces or internal details
    """

    @staticmethod
    async def handle_exception(request: Request, exc: Exception) -> JSONResponse:
        """
        Handle unhandled exceptions.

        Args:
            request: FastAPI request object
            exc: The unhandled exception

        Returns:
            Sanitized JSON error response
        """
        request_id = get_request_id(request)

        # Extract mission_id if present in request body
        mission_id = "unknown"
        try:
            body = await request.body()
            if body:
                import json
                data = json.loads(body)
                mission_id = data.get("mission_id", "unknown")
        except Exception:
            pass  # Body may not be JSON or already consumed

        # Log structured error with full context
        logger.exception(
            "Unhandled exception",
            extra={
                "request_id": request_id,
                "mission_id": mission_id,
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "stack_trace": traceback.format_exc(),
            },
        )

        # Return sanitized response
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_server_error",
                "message": "An unexpected error occurred",
                "request_id": request_id,
            },
        )


# Exception types that should return specific error codes
EXCEPTION_STATUS_MAP: dict[type[Exception], int] = {
    ValueError: 400,
    TypeError: 400,
    KeyError: 400,
}


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler entry point.

    Use with FastAPI exception handlers:
        app.add_exception_handler(Exception, global_exception_handler)
    """
    handler = ExceptionHandler()
    return await handler.handle_exception(request, exc)

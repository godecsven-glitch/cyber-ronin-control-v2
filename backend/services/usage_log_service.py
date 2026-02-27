"""Immutable usage log writer for billing and cap enforcement.

Every metered API action (publish, etc.) writes one append-only row
to the usage_log table. This function is called as a FastAPI BackgroundTask
after the response is sent — it must never raise.

The usage_log table is NEVER updated or deleted from application code.
resource_type is a normalized action name (not the full URL path) used for
efficient monthly cap queries via the composite index on (org_id, resource_type, timestamp_utc).
"""

import logging
import uuid
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def write_usage_log(
    org_id: uuid.UUID,
    endpoint: str,
    resource_type: str,
    project_id: str | None = None,
    compute_units: int = 1,
    tokens_used: int = 0,
) -> None:
    """Write one usage_log entry in a fresh DB session.

    Called via BackgroundTasks.add_task() after the response is sent.
    Never raises — all exceptions are caught and logged only.

    Args:
        org_id:       Organization that made the request.
        endpoint:     Full request path (for audit/debugging).
        resource_type: Normalized action name ('publish', 'render', etc.)
                       Used for monthly cap COUNT queries.
        project_id:   Optional production/project ID from the request context.
        compute_units: Abstract cost units (default 1 per request).
        tokens_used:  LLM tokens consumed (0 for non-AI endpoints).
    """
    try:
        from database.base import get_session_factory
        from database.models import UsageLog

        factory = get_session_factory()
        db = factory()
        try:
            entry = UsageLog(
                id=uuid.uuid4(),
                org_id=org_id,
                project_id=project_id,
                endpoint=endpoint,
                resource_type=resource_type,
                compute_units=compute_units,
                tokens_used=tokens_used,
                timestamp_utc=datetime.now(timezone.utc),
            )
            db.add(entry)
            db.commit()
        finally:
            db.close()
    except Exception as exc:
        # Never fail the caller — log and continue
        logger.warning(
            "usage_log write failed (non-blocking): %s",
            exc,
            extra={"org_id": str(org_id), "resource_type": resource_type},
        )

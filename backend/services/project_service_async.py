"""Async Project service utilities — Phase 26A.

This module provides async versions of project service functions
that work with AsyncSession.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import PlanLimitExceededError, TrialExpiredError
from database.models import Organization, Project


STARTER_PROJECT_CAP = 3


async def _enforce_plan_limits_async(db: AsyncSession, org_id: uuid.UUID) -> None:
    """Raise PlanLimitExceededError or TrialExpiredError when applicable (async).

    Called before creating any project or call sheet.
    Orgs without plan fields set (None) are treated as unrestricted (legacy).
    """
    result = await db.execute(
        select(Organization).where(Organization.id == org_id)
    )
    org = result.scalar_one_or_none()
    
    if org is None:
        return

    # Trial expiry check — blocks all creation when expired
    if org.plan_status == "trialing" and org.trial_ends_at is not None:
        if org.trial_ends_at < datetime.now(timezone.utc):
            raise TrialExpiredError()

    # Starter project cap
    if org.plan_type == "starter":
        result = await db.execute(
            select(Project).where(
                Project.org_id == org_id,
                Project.status.notin_(["closed", "archived"]),
            )
        )
        active_count = len(result.scalars().all())
        if active_count >= STARTER_PROJECT_CAP:
            raise PlanLimitExceededError(STARTER_PROJECT_CAP)

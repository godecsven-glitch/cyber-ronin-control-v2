"""SHOGUN Production Intelligence API — Phase 24.

Endpoint:
  POST /orgs/{org_id}/shogun/generate

Permission: owner and org_admin only (reuses Phase 23A require_org_admin_or_owner).
Cross-org: ctx.org_id must match org_id path parameter.

Option B: shares governance infrastructure (auth, audit, org scoping).
Does NOT touch call sheets, readiness snapshots, or org alerts.

No GET routes in Phase 24 — ProductionPackage lives in the HTTP response only.
Audit log (SHOGUN_PRODUCTION_PACKAGE_CREATED) is the governance record.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_org_admin_or_owner
from api.models.shogun_schemas import ProductionInput, ProductionPackage
from backend.services.shogun_orchestrator import generate_production_package
from core.auth import UserContext
from database.base import get_db

router = APIRouter(
    prefix="/orgs",
    tags=["shogun"],
)


@router.post(
    "/{org_id}/shogun/generate",
    response_model=ProductionPackage,
    status_code=status.HTTP_200_OK,
    summary="Generate a production intelligence package",
    description=(
        "Run SHOGUN: classify → mandate → parallel specialist execution → "
        "deterministic reconciliation → risk matrix → executive summary. "
        "Returns a complete ProductionPackage. "
        "Package persisted to production_packages table. "
        "Audit log captures governance metadata."
    ),
)
async def generate_production(
    org_id: uuid.UUID,
    body: ProductionInput,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> ProductionPackage:
    """Generate a complete production intelligence package via SHOGUN."""
    if ctx.org_id != org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you may only generate packages for your own organisation.",
        )

    return await generate_production_package(
        db,
        org_id=org_id,
        actor_id=ctx.user_id,
        input=body,
    )

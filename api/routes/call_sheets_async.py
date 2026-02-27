"""Async Call Sheet API routes — Phase 26A.

This module demonstrates async route handlers using the new async SQLAlchemy
infrastructure. Use these patterns when:

1. You need concurrent I/O operations
2. You're building new endpoints that don't depend on legacy sync code
3. You want better performance under high concurrency

Migration from sync:
    # Before (sync)
    from database.base import get_db
    from sqlalchemy.orm import Session
    
    @router.get("/{id}")
    def get_item(id: UUID, db: Session = Depends(get_db)):
        return service.get(db, id)
    
    # After (async)
    from database.async_base import get_async_db
    from sqlalchemy.ext.asyncio import AsyncSession
    
    @router.get("/{id}")
    async def get_item(id: UUID, db: AsyncSession = Depends(get_async_db)):
        return await service.get_async(db, id)

Note: This router is NOT mounted by default. To enable it, add to api/main.py:
    from api.routes import call_sheets_async
    app.include_router(call_sheets_async.router)
"""

import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies.auth_async import require_auth_async
from api.middleware.tier_enforcement import require_tier
from api.models.call_sheet_schemas import (
    CallSheetCreate,
    CallSheetEngineResponse,
    CallSheetResponse,
    CrewMemberCreate,
    CrewMemberResponse,
    EquipmentCreate,
    EquipmentResponse,
    LocationCreate,
    LocationResponse,
    ReadinessScoreResponse,
    RiskCreate,
    RiskResponse,
    SnapshotResponse,
)
from backend.services.call_sheet_service_async import AsyncCallSheetService
from core.exceptions import ReadinessThresholdError
from database.async_base import get_async_db
from database.models import CallSheetEvent

router = APIRouter(
    prefix="/call-sheets-async",
    tags=["call-sheets-async"],
    dependencies=[Depends(require_auth_async), Depends(require_tier)],
)

_service = AsyncCallSheetService()


# ============================================================================
# CALL SHEET CORE (Async)
# ============================================================================

@router.post("/", response_model=CallSheetResponse, status_code=status.HTTP_201_CREATED)
async def create_call_sheet(
    payload: CallSheetCreate,
    db: AsyncSession = Depends(get_async_db),
) -> CallSheetResponse:
    """Create a new call sheet (async)."""
    call_sheet = await _service.create(db, payload.production_id, payload.shooting_day_id)
    return CallSheetResponse.model_validate(call_sheet)


@router.get("/{call_sheet_id}", response_model=CallSheetResponse)
async def get_call_sheet(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> CallSheetResponse:
    """Get a call sheet with all sub-entities (async)."""
    call_sheet = await _service.get(db, call_sheet_id)
    if call_sheet is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetResponse.model_validate(call_sheet)


# ============================================================================
# READINESS (Async)
# ============================================================================

@router.post("/{call_sheet_id}/calculate", response_model=ReadinessScoreResponse)
async def calculate_readiness(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> ReadinessScoreResponse:
    """Compute and persist the readiness score (async)."""
    try:
        result = await _service.calculate_readiness(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return ReadinessScoreResponse(
        readiness_score=result.readiness_score,
        is_ready=result.is_ready,
        sub_scores=result.sub_scores,
        computed_at=result.computed_at,
    )


# ============================================================================
# SNAPSHOTS (Async)
# ============================================================================

@router.post("/{call_sheet_id}/publish", response_model=SnapshotResponse, status_code=status.HTTP_201_CREATED)
async def publish_call_sheet(
    call_sheet_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
) -> SnapshotResponse:
    """Publish a call sheet: compute readiness and create immutable snapshot (async)."""
    try:
        snapshot = await _service.publish(db, call_sheet_id)
    except ReadinessThresholdError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    # Write immutable usage log entry (background, non-blocking)
    from backend.services.usage_log_service import write_usage_log
    
    org_id = getattr(request.state, "org_id", None)
    if org_id is not None:
        background_tasks.add_task(
            write_usage_log,
            org_id=org_id,
            endpoint=request.url.path,
            resource_type="publish",
            project_id=str(call_sheet_id),
        )

    return SnapshotResponse.model_validate(snapshot)


@router.get("/{call_sheet_id}/snapshots", response_model=list[SnapshotResponse])
async def list_snapshots(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> list[SnapshotResponse]:
    """List all published snapshots for a call sheet (async)."""
    try:
        snapshots = await _service.get_snapshots(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return [SnapshotResponse.model_validate(s) for s in snapshots]


# ============================================================================
# SUB-ENTITIES (Async)
# ============================================================================

@router.post("/{call_sheet_id}/crew", response_model=CrewMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_crew_member(
    call_sheet_id: uuid.UUID,
    payload: CrewMemberCreate,
    db: AsyncSession = Depends(get_async_db),
) -> CrewMemberResponse:
    """Add a crew member to a call sheet (async)."""
    try:
        member = await _service.add_crew(
            db,
            call_sheet_id,
            name=payload.name,
            role=payload.role,
            department=payload.department,
            is_department_head=payload.is_department_head,
            contract_signed=payload.contract_signed,
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return CrewMemberResponse.model_validate(member)


@router.post("/{call_sheet_id}/equipment", response_model=EquipmentResponse, status_code=status.HTTP_201_CREATED)
async def add_equipment(
    call_sheet_id: uuid.UUID,
    payload: EquipmentCreate,
    db: AsyncSession = Depends(get_async_db),
) -> EquipmentResponse:
    """Add equipment to a call sheet (async)."""
    try:
        item = await _service.add_equipment(
            db,
            call_sheet_id,
            name=payload.name,
            category=payload.category,
            assigned=payload.assigned,
            conflict_flag=payload.conflict_flag,
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return EquipmentResponse.model_validate(item)


@router.post("/{call_sheet_id}/risks", response_model=RiskResponse, status_code=status.HTTP_201_CREATED)
async def add_risk(
    call_sheet_id: uuid.UUID,
    payload: RiskCreate,
    db: AsyncSession = Depends(get_async_db),
) -> RiskResponse:
    """Add a risk to a call sheet (async)."""
    try:
        risk = await _service.add_risk(
            db,
            call_sheet_id,
            description=payload.description,
            severity=payload.severity,
            status=payload.status,
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return RiskResponse.model_validate(risk)


@router.put("/{call_sheet_id}/location", response_model=LocationResponse)
async def set_location(
    call_sheet_id: uuid.UUID,
    payload: LocationCreate,
    db: AsyncSession = Depends(get_async_db),
) -> LocationResponse:
    """Set or replace the shooting location (async)."""
    try:
        location = await _service.set_location(
            db,
            call_sheet_id,
            name=payload.name,
            permit_status=payload.permit_status,
            insurance_verified=payload.insurance_verified,
            compliance_status=payload.compliance_status,
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return LocationResponse.model_validate(location)


# ============================================================================
# PHASE 25B — ENGINE LIFECYCLE (Async)
# ============================================================================

@router.post("/{call_sheet_id}/lock", response_model=CallSheetEngineResponse,
             tags=["call-sheet-engine"])
async def lock_call_sheet(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> CallSheetEngineResponse:
    """Freeze a draft call sheet. Locked sheets cannot be edited (async)."""
    try:
        cs = await _service.lock_call_sheet(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.post("/{call_sheet_id}/duplicate", response_model=CallSheetEngineResponse,
             status_code=status.HTTP_201_CREATED, tags=["call-sheet-engine"])
async def duplicate_call_sheet(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> CallSheetEngineResponse:
    """Create a new draft revision from any existing project call sheet (async)."""
    try:
        cs = await _service.duplicate_call_sheet(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.post("/{call_sheet_id}/mark-sent", response_model=CallSheetEngineResponse,
             tags=["call-sheet-engine"])
async def mark_sent(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> CallSheetEngineResponse:
    """Mark a locked call sheet as sent (async)."""
    try:
        cs = await _service.mark_sent(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.get("/{call_sheet_id}/pdf", tags=["call-sheet-engine"])
async def download_pdf(
    call_sheet_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
) -> Response:
    """Download the call sheet as a PDF (async).
    
    Note: PDF rendering is CPU-bound and remains synchronous.
    The database operations are async.
    """
    from fastapi.responses import HTMLResponse, Response
    from backend.services.pdf_service import (
        PDFUnavailableError,
        render_call_sheet_html,
        render_call_sheet_pdf,
        save_pdf,
    )
    
    try:
        cs = await _service.get_or_404(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        # PDF rendering is CPU-bound, run in thread pool
        import asyncio
        pdf_bytes = await asyncio.to_thread(render_call_sheet_pdf, cs)
        path = await asyncio.to_thread(save_pdf, cs.id, pdf_bytes)
        
        # Persist path and log download event
        cs.pdf_path = path
        db.add(CallSheetEvent(
            call_sheet_id=cs.id,
            org_id=cs.org_id,
            event_type="pdf_downloaded",
        ))
        await db.commit()
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="call_sheet_v{cs.version}.pdf"'},
        )
    except PDFUnavailableError:
        html = await asyncio.to_thread(render_call_sheet_html, cs)
        return HTMLResponse(content=html, status_code=200)

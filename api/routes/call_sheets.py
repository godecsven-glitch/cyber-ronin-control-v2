"""Call Sheet API routes.

All routes require authentication: JWT Bearer token (human/UI) or X-API-Key (CLI/service).
Database session injected via Depends(get_db).
"""

import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_auth
from api.middleware.tier_enforcement import require_tier
from backend.services.usage_log_service import write_usage_log
from fastapi.responses import HTMLResponse, Response
from api.models.call_sheet_schemas import (
    BudgetUpdate,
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
from backend.services.call_sheet_service import CallSheetService
from database.models import CallSheetEvent
from backend.services.pdf_service import (
    PDFUnavailableError,
    render_call_sheet_html,
    render_call_sheet_pdf,
    save_pdf,
)
from core.exceptions import ReadinessThresholdError
from database.base import get_db

router = APIRouter(
    prefix="/call-sheets",
    tags=["call-sheets"],
    dependencies=[Depends(require_auth), Depends(require_tier)],
)

_service = CallSheetService()


# ============================================================================
# CALL SHEET CORE
# ============================================================================

@router.post("/", response_model=CallSheetResponse, status_code=status.HTTP_201_CREATED)
def create_call_sheet(
    payload: CallSheetCreate,
    db: Session = Depends(get_db),
) -> CallSheetResponse:
    """Create a new call sheet."""
    call_sheet = _service.create(db, payload.production_id, payload.shooting_day_id)
    return CallSheetResponse.model_validate(call_sheet)


@router.get("/{call_sheet_id}", response_model=CallSheetResponse)
def get_call_sheet(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CallSheetResponse:
    """Get a call sheet with all sub-entities."""
    call_sheet = _service.get(db, call_sheet_id)
    if call_sheet is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetResponse.model_validate(call_sheet)


# ============================================================================
# READINESS
# ============================================================================

@router.post("/{call_sheet_id}/calculate", response_model=ReadinessScoreResponse)
def calculate_readiness(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReadinessScoreResponse:
    """Compute and persist the readiness score."""
    try:
        result = _service.calculate_readiness(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return ReadinessScoreResponse(
        readiness_score=result.readiness_score,
        is_ready=result.is_ready,
        sub_scores=result.sub_scores,
        computed_at=result.computed_at,
    )


# ============================================================================
# SNAPSHOTS
# ============================================================================

@router.post("/{call_sheet_id}/publish", response_model=SnapshotResponse, status_code=status.HTTP_201_CREATED)
def publish_call_sheet(
    call_sheet_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> SnapshotResponse:
    """Publish a call sheet: compute readiness and create immutable snapshot."""
    try:
        snapshot = _service.publish(db, call_sheet_id)
    except ReadinessThresholdError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    # Write immutable usage log entry (background, non-blocking)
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
def list_snapshots(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> list[SnapshotResponse]:
    """List all published snapshots for a call sheet."""
    try:
        snapshots = _service.get_snapshots(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return [SnapshotResponse.model_validate(s) for s in snapshots]


# ============================================================================
# SUB-ENTITIES
# ============================================================================

@router.post("/{call_sheet_id}/crew", response_model=CrewMemberResponse, status_code=status.HTTP_201_CREATED)
def add_crew_member(
    call_sheet_id: uuid.UUID,
    payload: CrewMemberCreate,
    db: Session = Depends(get_db),
) -> CrewMemberResponse:
    """Add a crew member to a call sheet."""
    try:
        member = _service.add_crew(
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
def add_equipment(
    call_sheet_id: uuid.UUID,
    payload: EquipmentCreate,
    db: Session = Depends(get_db),
) -> EquipmentResponse:
    """Add equipment to a call sheet."""
    try:
        item = _service.add_equipment(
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
def add_risk(
    call_sheet_id: uuid.UUID,
    payload: RiskCreate,
    db: Session = Depends(get_db),
) -> RiskResponse:
    """Add a risk to a call sheet."""
    try:
        risk = _service.add_risk(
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
def set_location(
    call_sheet_id: uuid.UUID,
    payload: LocationCreate,
    db: Session = Depends(get_db),
) -> LocationResponse:
    """Set or replace the shooting location."""
    try:
        location = _service.set_location(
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


@router.put("/{call_sheet_id}/budget", response_model=CallSheetResponse)
def set_budget(
    call_sheet_id: uuid.UUID,
    payload: BudgetUpdate,
    db: Session = Depends(get_db),
) -> CallSheetResponse:
    """Set or update the budget."""
    try:
        call_sheet = _service.set_budget(
            db, call_sheet_id, payload.budget_total, payload.budget_spent
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    return CallSheetResponse.model_validate(call_sheet)


# ============================================================================
# PHASE 25B — ENGINE LIFECYCLE
# ============================================================================

@router.post("/{call_sheet_id}/lock", response_model=CallSheetEngineResponse,
             tags=["call-sheet-engine"])
def lock_call_sheet(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CallSheetEngineResponse:
    """Freeze a draft call sheet.  Locked sheets cannot be edited."""
    try:
        cs = _service.lock_call_sheet(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.post("/{call_sheet_id}/duplicate", response_model=CallSheetEngineResponse,
             status_code=status.HTTP_201_CREATED, tags=["call-sheet-engine"])
def duplicate_call_sheet(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CallSheetEngineResponse:
    """Create a new draft revision from any existing project call sheet."""
    try:
        cs = _service.duplicate_call_sheet(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.post("/{call_sheet_id}/mark-sent", response_model=CallSheetEngineResponse,
             tags=["call-sheet-engine"])
def mark_sent(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> CallSheetEngineResponse:
    """Mark a locked call sheet as sent."""
    try:
        cs = _service.mark_sent(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")
    return CallSheetEngineResponse.model_validate(cs)


@router.get("/{call_sheet_id}/pdf", tags=["call-sheet-engine"])
def download_pdf(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Response:
    """Download the call sheet as a PDF.

    Falls back to HTML if WeasyPrint/system libraries are unavailable.
    Caches the PDF path on the model after first generation.
    """
    try:
        cs = _service.get_or_404(db, call_sheet_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        pdf_bytes = render_call_sheet_pdf(cs)
        path = save_pdf(cs.id, pdf_bytes)
        # Persist path and log download event
        cs.pdf_path = path
        db.add(CallSheetEvent(
            call_sheet_id=cs.id,
            org_id=cs.org_id,
            event_type="pdf_downloaded",
        ))
        db.commit()
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="call_sheet_v{cs.version}.pdf"'},
        )
    except PDFUnavailableError:
        html = render_call_sheet_html(cs)
        return HTMLResponse(content=html, status_code=200)

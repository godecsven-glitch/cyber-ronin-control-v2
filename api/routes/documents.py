"""Document System API routes (Phase 20).

Endpoints for controlled document editing, AI suggestion approval,
rendering, version history, and PDF export.

All routes require X-API-Key authentication.
Database session injected via Depends(get_db).

Endpoint summary:
  POST   /documents/{id}/render                       → render HTML, store snapshot
  GET    /documents/{id}/preview                      → preview HTML (no snapshot)
  GET    /documents/{id}/export/pdf                   → export latest snapshot as PDF
  GET    /documents/{id}/export/pdf/{snapshot_id}     → export specific snapshot as PDF
  GET    /documents/{id}/versions                     → list all snapshots (version history)
  POST   /documents/{id}/blocks/{field_id}            → create/update editable block
  GET    /documents/{id}/blocks/{field_id}            → get current editable block
  DELETE /documents/{id}/blocks/{field_id}            → reset editable block to empty
  POST   /documents/{id}/suggestions/{field_id}       → submit AI suggestion (pending)
  GET    /documents/{id}/suggestions/{field_id}       → get current suggestion for field
  POST   /documents/{id}/suggestions/{suggestion_id}/approve → approve AI suggestion
  POST   /documents/{id}/suggestions/{suggestion_id}/reject  → reject AI suggestion
  DELETE /documents/{id}/override                    → clear override flag
"""

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from api.dependencies.auth import require_auth
from api.middleware.tier_enforcement import require_tier
from api.models.document_schemas import (
    AISuggestionApprove,
    AISuggestionCreate,
    AISuggestionReject,
    AISuggestionResponse,
    DocumentRenderResponse,
    EditableBlockResponse,
    EditBlockRequest,
    OverrideFlagClear,
    VersionHistoryItem,
)
from backend.services.document_export import DocumentExporter
from backend.services.template_engine import TEMPLATE_MAP, TemplateEngine
from core.exceptions import (
    EditableBlockTooLongError,
    LockedFieldError,
)
from database.base import get_db
from database.models import CallSheet, CallSheetSnapshot, DocumentAISuggestion

router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    dependencies=[Depends(require_auth), Depends(require_tier)],
)

_engine = TemplateEngine()
_exporter = DocumentExporter()


# ============================================================================
# RENDER + PREVIEW
# ============================================================================

@router.post(
    "/{call_sheet_id}/render",
    response_model=DocumentRenderResponse,
    status_code=status.HTTP_201_CREATED,
)
def render_document(
    call_sheet_id: uuid.UUID,
    template: Literal[
        "call_sheet", "crew_list", "equipment_manifest",
        "budget_summary", "risk_report", "operational_notice"
    ] = "call_sheet",
    db: Session = Depends(get_db),
) -> DocumentRenderResponse:
    """
    Render the document from source data and store an immutable snapshot.

    Increments major version. Resets minor version to 0.
    Returns the snapshot metadata.
    """
    try:
        snapshot = _engine.render(db, call_sheet_id, template_name=template)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    cs = db.get(CallSheet, call_sheet_id)
    version_display = f"v{cs.version}.{cs.minor_version}" if cs else f"v{snapshot.version}.0"

    return DocumentRenderResponse(
        snapshot_id=snapshot.id,
        call_sheet_id=snapshot.call_sheet_id,
        version=snapshot.version,
        version_display=version_display,
        created_at=snapshot.created_at,
        html_available=bool(snapshot.html_content),
    )


@router.get("/{call_sheet_id}/preview")
def preview_document(
    call_sheet_id: uuid.UUID,
    template: Literal[
        "call_sheet", "crew_list", "equipment_manifest",
        "budget_summary", "risk_report", "operational_notice"
    ] = "call_sheet",
    db: Session = Depends(get_db),
) -> Response:
    """
    Render and return HTML for preview. Does NOT create a snapshot or increment version.
    """
    try:
        html = _engine.render_html_only(db, call_sheet_id, template_name=template)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    return Response(content=html, media_type="text/html")


# ============================================================================
# PDF EXPORT
# ============================================================================

@router.get("/{call_sheet_id}/export/pdf")
def export_pdf_latest(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Response:
    """Export the latest snapshot of a call sheet as PDF."""
    try:
        pdf_bytes = _exporter.export_pdf(db, call_sheet_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ImportError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=call_sheet_{call_sheet_id}.pdf"
        },
    )


@router.get("/{call_sheet_id}/export/pdf/{snapshot_id}")
def export_pdf_snapshot(
    call_sheet_id: uuid.UUID,
    snapshot_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> Response:
    """Export a specific snapshot of a call sheet as PDF."""
    try:
        pdf_bytes = _exporter.export_pdf(db, call_sheet_id, snapshot_id=snapshot_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ImportError as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=snapshot_{snapshot_id}.pdf"
        },
    )


# ============================================================================
# VERSION HISTORY
# ============================================================================

@router.get("/{call_sheet_id}/versions", response_model=list[VersionHistoryItem])
def list_versions(
    call_sheet_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> list[VersionHistoryItem]:
    """List all snapshots for a call sheet, newest first."""
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    snapshots = (
        db.query(CallSheetSnapshot)
        .filter(CallSheetSnapshot.call_sheet_id == call_sheet_id)
        .order_by(CallSheetSnapshot.created_at.desc())
        .all()
    )
    return [
        VersionHistoryItem(
            snapshot_id=s.id,
            version=s.version,
            created_at=s.created_at,
            has_html=bool(s.html_content),
        )
        for s in snapshots
    ]


# ============================================================================
# EDITABLE BLOCKS
# ============================================================================

@router.post(
    "/{call_sheet_id}/blocks/{field_id}",
    response_model=EditableBlockResponse,
    status_code=status.HTTP_200_OK,
)
def edit_block(
    call_sheet_id: uuid.UUID,
    field_id: str,
    payload: EditBlockRequest,
    db: Session = Depends(get_db),
) -> EditableBlockResponse:
    """
    Create or update a STRUCTURED_EDITABLE_BLOCK field.

    Increments CallSheet.minor_version on success.
    Returns 422 if field_id is SYSTEM_LOCKED or DATA_BOUND.
    Returns 422 if value exceeds character limit.
    """
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        block = _engine.edit_block(
            db,
            call_sheet_id,
            field_id=field_id,
            value=payload.value,
            edited_by=payload.edited_by,
        )
    except LockedFieldError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except EditableBlockTooLongError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    return EditableBlockResponse.model_validate(block)


@router.get(
    "/{call_sheet_id}/blocks/{field_id}",
    response_model=EditableBlockResponse,
)
def get_block(
    call_sheet_id: uuid.UUID,
    field_id: str,
    db: Session = Depends(get_db),
) -> EditableBlockResponse:
    """Get the current value of an editable block."""
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    block = _engine.get_block(db, call_sheet_id, field_id)
    if block is None:
        raise HTTPException(status_code=404, detail=f"No block found for field '{field_id}'")

    return EditableBlockResponse.model_validate(block)


@router.delete(
    "/{call_sheet_id}/blocks/{field_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def reset_block(
    call_sheet_id: uuid.UUID,
    field_id: str,
    db: Session = Depends(get_db),
) -> None:
    """
    Reset an editable block to empty (system default).

    Increments minor_version. The block record is deleted.
    """
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    _engine.reset_block(db, call_sheet_id, field_id)


# ============================================================================
# AI SUGGESTIONS
# ============================================================================

@router.post(
    "/{call_sheet_id}/suggestions/{field_id}",
    response_model=AISuggestionResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_ai_suggestion(
    call_sheet_id: uuid.UUID,
    field_id: str,
    payload: AISuggestionCreate,
    db: Session = Depends(get_db),
) -> AISuggestionResponse:
    """
    Submit an AI-generated suggestion for a field (status=pending).

    Only AI_SUGGESTED_BLOCK fields are accepted.
    Replaces any existing pending suggestion for this field.
    """
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        suggestion = _engine.submit_ai_suggestion(
            db,
            call_sheet_id,
            field_id=field_id,
            ai_generated_value=payload.ai_generated_value,
        )
    except LockedFieldError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    return AISuggestionResponse.model_validate(suggestion)


@router.get(
    "/{call_sheet_id}/suggestions/{field_id}",
    response_model=AISuggestionResponse,
)
def get_suggestion(
    call_sheet_id: uuid.UUID,
    field_id: str,
    db: Session = Depends(get_db),
) -> AISuggestionResponse:
    """Get the latest AI suggestion for a field."""
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    suggestion = (
        db.query(DocumentAISuggestion)
        .filter(
            DocumentAISuggestion.call_sheet_id == call_sheet_id,
            DocumentAISuggestion.field_id == field_id,
        )
        .order_by(DocumentAISuggestion.created_at.desc())
        .first()
    )
    if suggestion is None:
        raise HTTPException(
            status_code=404,
            detail=f"No AI suggestion found for field '{field_id}'",
        )

    return AISuggestionResponse.model_validate(suggestion)


@router.post(
    "/{call_sheet_id}/suggestions/{suggestion_id}/approve",
    response_model=AISuggestionResponse,
)
def approve_suggestion(
    call_sheet_id: uuid.UUID,
    suggestion_id: uuid.UUID,
    payload: AISuggestionApprove,
    db: Session = Depends(get_db),
) -> AISuggestionResponse:
    """
    Approve an AI suggestion.

    Optionally provide an edited approved_value.
    Defaults to ai_generated_value if approved_value is omitted.
    """
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        suggestion = _engine.approve_suggestion(
            db,
            suggestion_id,
            approved_value=payload.approved_value,
            reviewed_by=payload.reviewed_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    return AISuggestionResponse.model_validate(suggestion)


@router.post(
    "/{call_sheet_id}/suggestions/{suggestion_id}/reject",
    response_model=AISuggestionResponse,
)
def reject_suggestion(
    call_sheet_id: uuid.UUID,
    suggestion_id: uuid.UUID,
    payload: AISuggestionReject,
    db: Session = Depends(get_db),
) -> AISuggestionResponse:
    """Reject an AI suggestion."""
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    try:
        suggestion = _engine.reject_suggestion(
            db,
            suggestion_id,
            reviewed_by=payload.reviewed_by,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    return AISuggestionResponse.model_validate(suggestion)


# ============================================================================
# OVERRIDE FLAG
# ============================================================================

@router.delete(
    "/{call_sheet_id}/override",
    status_code=status.HTTP_204_NO_CONTENT,
)
def clear_override_flag(
    call_sheet_id: uuid.UUID,
    payload: OverrideFlagClear,
    db: Session = Depends(get_db),
) -> None:
    """
    Clear the override flag on a call sheet after resolving the conflict.

    Requires a resolution_note documenting how the conflict was resolved.
    Recalculates readiness after clearing (penalty removed).
    """
    cs = db.get(CallSheet, call_sheet_id)
    if cs is None:
        raise HTTPException(status_code=404, detail="Call sheet not found")

    cs.override_flag = False
    cs.override_reason = f"Resolved: {payload.resolution_note}"
    cs.override_detected_at = None
    db.commit()

"""User Document API routes (Phase 21 — User Extensibility, Phase 23D — Audit Log, Phase 26 — Document Center).

Endpoints:
  POST   /user-documents/                        — Create document record (metadata only)
  POST   /user-documents/upload                  — Upload file with metadata
  GET    /user-documents/{id}                    — Get document by ID
  GET    /user-documents/{id}/download           — Download file
  GET    /user-documents/                        — List documents (filterable)
  POST   /user-documents/{id}/verify             — Mark verified  [audit logged]
  POST   /user-documents/{id}/reject             — Mark rejected  [audit logged]
  POST   /user-documents/{id}/link               — Link to entity
  PATCH  /user-documents/{id}/required           — Set required_for_readiness
  DELETE /user-documents/{id}                    — Soft archive   [audit logged]

Storage:
  - Local filesystem (default)
  - Google Drive (optional, set GOOGLE_DRIVE_ENABLED=true)
  - Hybrid mode (local primary + Google Drive backup)

Audit events emitted:
  DOCUMENT_STATUS_CHANGED — when verification_status changes
  DOCUMENT_ARCHIVED       — when a document is soft-archived
  DOCUMENT_UPLOADED       — when a new file is uploaded
"""

import uuid
from datetime import datetime, timezone
from io import BytesIO

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import StreamingResponse

from api.dependencies.auth import require_auth
from api.middleware.tier_enforcement import require_tier
from sqlalchemy.orm import Session

from api.models.user_document_schemas import (
    LinkedEntityType,
    StorageInfoResponse,
    UserDocumentCreate,
    UserDocumentLink,
    UserDocumentListResponse,
    UserDocumentReject,
    UserDocumentRequiredFlag,
    UserDocumentResponse,
    UserDocumentVerify,
)
from backend.services import audit_service
import logging
from backend.storage.manager import StorageManager
from core.constants import STORAGE_BASE_PATH
from database.base import get_db
from database.models import UserDocument

logger = logging.getLogger(__name__)

# Initialize storage manager
storage_manager = StorageManager()

router = APIRouter(
    prefix="/user-documents",
    tags=["user-documents"],
    dependencies=[Depends(require_auth), Depends(require_tier)],
)


def _get_doc_or_404(doc_id: uuid.UUID, db: Session) -> UserDocument:
    doc = db.get(UserDocument, doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail=f"UserDocument {doc_id} not found")
    return doc


def _build_file_path(
    production_id: str | None,
    doc_id: uuid.UUID,
    file_type: str,
) -> str:
    """Construct deterministic storage path from metadata.

    Structure: storage/productions/{production_id}/documents/{doc_id}.{ext}
    If production_id is None, stored under storage/productions/global/documents/
    """
    prod_segment = production_id or "global"
    ext = file_type.split("/")[-1] if "/" in file_type else file_type
    return f"{STORAGE_BASE_PATH}/{prod_segment}/documents/{doc_id}.{ext}"


# ---------------------------------------------------------------------------
# CREATE
# ---------------------------------------------------------------------------

@router.post("/", response_model=UserDocumentResponse, status_code=201)
def create_user_document(
    body: UserDocumentCreate,
    db: Session = Depends(get_db),
) -> UserDocumentResponse:
    """Register a new user document record.

    The file_path in the request body should be the caller's storage path,
    OR leave blank / let the system construct a deterministic path.
    Structured path is enforced: storage/productions/{prod_id}/documents/...
    
    Phase 26 — Document Center: Supports folder-based organization and project linkage.
    """
    doc_id = uuid.uuid4()
    file_path = body.file_path or _build_file_path(body.production_id, doc_id, body.file_type)

    doc = UserDocument(
        id=doc_id,
        production_id=body.production_id,
        shooting_day_id=body.shooting_day_id,
        project_id=body.project_id,
        category=body.category,
        folder=body.folder,
        title=body.title,
        file_path=file_path,
        file_type=body.file_type,
        file_size=body.file_size,
        uploaded_by=body.uploaded_by,
        uploaded_by_id=body.uploaded_by_id,
        linked_entity_type=body.linked_entity_type,
        linked_entity_id=body.linked_entity_id,
        expiry_date=body.expiry_date,
        required_for_readiness=body.required_for_readiness,
        verification_status="pending",
        version=1,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


# ---------------------------------------------------------------------------
# FILE UPLOAD (Phase 26 — Document Center)
# ---------------------------------------------------------------------------

@router.post("/upload", response_model=UserDocumentResponse, status_code=201)
async def upload_document_file(
    request: Request,
    file: UploadFile = File(...),
    title: str | None = Form(None),
    category: str = Form("CUSTOM"),
    folder: str = Form("pre-production"),
    project_id: uuid.UUID | None = Form(None),
    production_id: str | None = Form(None),
    expiry_date: str | None = Form(None),
    required_for_readiness: bool = Form(False),
    db: Session = Depends(get_db),
    ctx=Depends(require_auth),
) -> UserDocumentResponse:
    """Upload a file with metadata.
    
    File is stored according to STORAGE_MODE env var:
    - local: Files stored on server filesystem
    - google_drive: Files stored in Google Drive
    - hybrid: Files stored locally AND backed up to Google Drive
    """
    # Read file data
    file_data = await file.read()
    file_size = len(file_data)
    
    # Use filename as title if not provided
    filename = file.filename or "unnamed"
    doc_title = title or filename
    
    # Upload to storage
    try:
        storage_result = await storage_manager.upload_file(
            file_data=BytesIO(file_data),
            filename=filename,
            folder=folder,
        )
    except Exception as e:
        logger.error(f"Storage upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    # Create database record
    doc_id = uuid.uuid4()
    doc = UserDocument(
        id=doc_id,
        production_id=production_id,
        project_id=project_id,
        category=category,
        folder=folder,
        title=doc_title,
        file_path=storage_result["path"],
        file_type=file.content_type or "application/octet-stream",
        file_size=file_size,
        uploaded_by=ctx.email if ctx else "unknown",
        uploaded_by_id=ctx.user_id if ctx else None,
        expiry_date=expiry_date,
        required_for_readiness=required_for_readiness,
        verification_status="pending",
        version=1,
        storage_provider=storage_result["provider"],
        storage_external_id=storage_result.get("external_id"),
        storage_secondary_provider=storage_result["secondary"]["provider"] if storage_result.get("secondary") else None,
        storage_secondary_id=storage_result["secondary"]["external_id"] if storage_result.get("secondary") else None,
    )
    
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # Audit log
    if doc.org_id is not None:
        audit_service.log_event(
            db,
            org_id=doc.org_id,
            actor_id=ctx.user_id if ctx else None,
            action_type="DOCUMENT_UPLOADED",
            entity_type="DOCUMENT",
            entity_id=doc.id,
            metadata={
                "filename": filename,
                "size": file_size,
                "provider": storage_result["provider"],
                "folder": folder,
            },
        )
    
    logger.info(f"Document uploaded: {doc_title} ({file_size} bytes) to {storage_result['provider']}")
    return UserDocumentResponse.from_model(doc)


@router.get("/{doc_id}/download")
async def download_document_file(
    doc_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> StreamingResponse:
    """Download the actual file content."""
    doc = _get_doc_or_404(doc_id, db)
    
    try:
        file_data = await storage_manager.download_file(
            provider=doc.storage_provider,
            file_path=doc.storage_external_id or doc.file_path,
        )
        
        return StreamingResponse(
            file_data,
            media_type=doc.file_type,
            headers={
                "Content-Disposition": f'attachment; filename="{doc.title}"'
            }
        )
    except Exception as e:
        logger.error(f"Download failed for {doc_id}: {e}")
        raise HTTPException(status_code=500, detail="File download failed")


@router.get("/storage/info", response_model=StorageInfoResponse)
def get_storage_info() -> StorageInfoResponse:
    """Get current storage configuration."""
    return StorageInfoResponse(**storage_manager.get_storage_info())


# ---------------------------------------------------------------------------
# READ
# ---------------------------------------------------------------------------

@router.get("/{doc_id}", response_model=UserDocumentResponse)
def get_user_document(
    doc_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> UserDocumentResponse:
    """Get a single user document by ID."""
    return UserDocumentResponse.from_model(_get_doc_or_404(doc_id, db))


@router.get("/", response_model=UserDocumentListResponse)
def list_user_documents(
    production_id: str | None = Query(None),
    project_id: uuid.UUID | None = Query(None),
    entity_type: LinkedEntityType | None = Query(None),
    entity_id: str | None = Query(None),
    verification_status: str | None = Query(None),
    folder: str | None = Query(None, description="Filter by folder: development, pre-production, production, post-production, delivery, client-management"),
    required_for_readiness: bool | None = Query(None),
    include_archived: bool = Query(False, description="Include soft-archived documents"),
    db: Session = Depends(get_db),
) -> UserDocumentListResponse:
    """List user documents with optional filters.

    Archived documents are excluded by default. Pass include_archived=true to
    include them. All other filters are AND-combined.
    
    Phase 26 — Document Center: Added folder and project_id filters.
    """
    q = db.query(UserDocument)
    if not include_archived:
        q = q.filter(UserDocument.archived_at.is_(None))
    if production_id is not None:
        q = q.filter(UserDocument.production_id == production_id)
    if project_id is not None:
        q = q.filter(UserDocument.project_id == project_id)
    if entity_type is not None:
        q = q.filter(UserDocument.linked_entity_type == entity_type)
    if entity_id is not None:
        q = q.filter(UserDocument.linked_entity_id == entity_id)
    if verification_status is not None:
        q = q.filter(UserDocument.verification_status == verification_status)
    if folder is not None:
        q = q.filter(UserDocument.folder == folder)
    if required_for_readiness is not None:
        q = q.filter(UserDocument.required_for_readiness == required_for_readiness)

    docs = q.order_by(UserDocument.uploaded_at.desc()).all()
    return UserDocumentListResponse(
        documents=[UserDocumentResponse.from_model(d) for d in docs],
        total=len(docs),
    )


# ---------------------------------------------------------------------------
# VERIFICATION WORKFLOW
# ---------------------------------------------------------------------------

@router.post("/{doc_id}/verify", response_model=UserDocumentResponse)
def verify_user_document(
    doc_id: uuid.UUID,
    body: UserDocumentVerify,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    ctx=Depends(require_auth),
) -> UserDocumentResponse:
    """Mark a document as verified. [audit logged]

    Only pending or rejected documents can be verified.
    """
    doc = _get_doc_or_404(doc_id, db)
    if doc.verification_status == "verified":
        raise HTTPException(status_code=409, detail="Document is already verified")

    old_status = doc.verification_status
    doc.verification_status = "verified"
    doc.reviewed_by = body.verified_by
    doc.reviewed_by_id = body.verified_by_id
    doc.reviewed_at = datetime.now(timezone.utc)
    doc.review_notes = body.review_notes

    if doc.org_id is not None:
        actor_id = ctx.user_id if ctx is not None else None
        audit_service.log_event(
            db,
            org_id=doc.org_id,
            actor_id=actor_id,
            action_type="DOCUMENT_STATUS_CHANGED",
            entity_type="DOCUMENT",
            entity_id=doc.id,
            metadata={
                "old_status": old_status, 
                "new_status": "verified",
                "reviewed_by": body.verified_by,
                "review_notes": body.review_notes
            },
        )

    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


@router.post("/{doc_id}/reject", response_model=UserDocumentResponse)
def reject_user_document(
    doc_id: uuid.UUID,
    body: UserDocumentReject,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    ctx=Depends(require_auth),
) -> UserDocumentResponse:
    """Reject a document. [audit logged]

    Only pending documents can be rejected. Rejected documents do not count
    as verified for compliance purposes.
    """
    doc = _get_doc_or_404(doc_id, db)
    if doc.verification_status != "pending":
        raise HTTPException(
            status_code=409,
            detail=f"Cannot reject a document with status '{doc.verification_status}'",
        )

    old_status = doc.verification_status
    doc.verification_status = "rejected"
    doc.reviewed_by = body.rejected_by
    doc.reviewed_by_id = body.rejected_by_id
    doc.reviewed_at = datetime.now(timezone.utc)
    doc.review_notes = body.reason

    if doc.org_id is not None:
        actor_id = ctx.user_id if ctx is not None else None
        audit_service.log_event(
            db,
            org_id=doc.org_id,
            actor_id=actor_id,
            action_type="DOCUMENT_STATUS_CHANGED",
            entity_type="DOCUMENT",
            entity_id=doc.id,
            metadata={
                "old_status": old_status, 
                "new_status": "rejected",
                "rejected_by": body.rejected_by,
                "reason": body.reason
            },
        )

    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


# ---------------------------------------------------------------------------
# ENTITY LINKAGE
# ---------------------------------------------------------------------------

@router.post("/{doc_id}/link", response_model=UserDocumentResponse)
def link_user_document(
    doc_id: uuid.UUID,
    body: UserDocumentLink,
    db: Session = Depends(get_db),
) -> UserDocumentResponse:
    """Link a document to an entity (crew member, equipment, location, etc.).

    Re-linking replaces any existing linkage. Verification status is reset
    to pending when linkage changes (the context of the document has changed).
    """
    doc = _get_doc_or_404(doc_id, db)
    linkage_changed = (
        doc.linked_entity_type != body.linked_entity_type
        or doc.linked_entity_id != body.linked_entity_id
    )
    doc.linked_entity_type = body.linked_entity_type
    doc.linked_entity_id = body.linked_entity_id
    if linkage_changed and doc.verification_status == "verified":
        # Re-verify required when document moves to a new entity
        doc.verification_status = "pending"
    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


# ---------------------------------------------------------------------------
# REQUIRED FLAG
# ---------------------------------------------------------------------------

@router.patch("/{doc_id}/required", response_model=UserDocumentResponse)
def set_required_for_readiness(
    doc_id: uuid.UUID,
    body: UserDocumentRequiredFlag,
    db: Session = Depends(get_db),
) -> UserDocumentResponse:
    """Set or clear the required_for_readiness flag.

    When True, readiness engine penalises if this document is unverified or expired.
    """
    doc = _get_doc_or_404(doc_id, db)
    doc.required_for_readiness = body.required_for_readiness
    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


# ---------------------------------------------------------------------------
# ARCHIVE (replaces hard DELETE — Phase 23D)
# ---------------------------------------------------------------------------

@router.delete("/{doc_id}", status_code=204)
def archive_user_document(
    doc_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    ctx=Depends(require_auth),
) -> None:
    """Soft-archive a user document. [audit logged]

    Sets archived_at timestamp. The record is retained (governance requirement).
    Archived documents are excluded from list results by default.
    Does not delete the underlying file — file cleanup is a storage-layer concern.
    """
    doc = _get_doc_or_404(doc_id, db)

    if doc.archived_at is not None:
        raise HTTPException(status_code=409, detail="Document is already archived.")

    doc.archived_at = datetime.now(timezone.utc)

    if doc.org_id is not None:
        actor_id = ctx.user_id if ctx is not None else None
        audit_service.log_event(
            db,
            org_id=doc.org_id,
            actor_id=actor_id,
            action_type="DOCUMENT_ARCHIVED",
            entity_type="DOCUMENT",
            entity_id=doc.id,
            metadata={},
        )

    db.commit()


# ---------------------------------------------------------------------------
# DOCUMENT CENTER — PHASE 26
# ---------------------------------------------------------------------------

from pydantic import BaseModel, Field

class DocumentMoveRequest(BaseModel):
    """Move a document to a different folder."""
    folder: str = Field(..., pattern="^(development|pre-production|production|post-production|delivery|client-management)$")
    moved_by: str = Field(..., min_length=1, max_length=255)


class DocumentStatsResponse(BaseModel):
    """Document statistics for the Document Center dashboard."""
    total: int
    by_folder: dict[str, int]
    by_status: dict[str, int]
    pending_approval: int
    expired: int
    expiring_soon: int  # within 30 days


@router.post("/{doc_id}/move", response_model=UserDocumentResponse)
def move_document(
    doc_id: uuid.UUID,
    body: DocumentMoveRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    ctx=Depends(require_auth),
) -> UserDocumentResponse:
    """Move a document to a different folder. [audit logged]
    
    Folder options: development, pre-production, production, post-production, delivery, client-management
    """
    doc = _get_doc_or_404(doc_id, db)
    old_folder = doc.folder
    doc.folder = body.folder
    
    if doc.org_id is not None:
        actor_id = ctx.user_id if ctx is not None else None
        audit_service.log_event(
            db,
            org_id=doc.org_id,
            actor_id=actor_id,
            action_type="DOCUMENT_MOVED",
            entity_type="DOCUMENT",
            entity_id=doc.id,
            metadata={
                "old_folder": old_folder,
                "new_folder": body.folder,
                "moved_by": body.moved_by
            },
        )
    
    db.commit()
    db.refresh(doc)
    return UserDocumentResponse.from_model(doc)


@router.get("/stats/dashboard", response_model=DocumentStatsResponse)
def get_document_stats(
    project_id: uuid.UUID | None = Query(None),
    production_id: str | None = Query(None),
    db: Session = Depends(get_db),
) -> DocumentStatsResponse:
    """Get document statistics for the Document Center dashboard.
    
    Returns counts by folder, status, and expiration state.
    """
    from datetime import date, timedelta
    
    q = db.query(UserDocument).filter(UserDocument.archived_at.is_(None))
    if project_id is not None:
        q = q.filter(UserDocument.project_id == project_id)
    if production_id is not None:
        q = q.filter(UserDocument.production_id == production_id)
    
    docs = q.all()
    
    # Calculate stats
    total = len(docs)
    by_folder = {}
    by_status = {"pending": 0, "verified": 0, "rejected": 0}
    pending_approval = 0
    expired = 0
    expiring_soon = 0
    
    today = date.today()
    soon_threshold = today + timedelta(days=30)
    
    for doc in docs:
        # By folder
        by_folder[doc.folder] = by_folder.get(doc.folder, 0) + 1
        
        # By status
        by_status[doc.verification_status] = by_status.get(doc.verification_status, 0) + 1
        
        # Pending approval
        if doc.verification_status == "pending":
            pending_approval += 1
        
        # Expiration tracking
        if doc.expiry_date:
            if doc.expiry_date < today:
                expired += 1
            elif doc.expiry_date <= soon_threshold:
                expiring_soon += 1
    
    return DocumentStatsResponse(
        total=total,
        by_folder=by_folder,
        by_status=by_status,
        pending_approval=pending_approval,
        expired=expired,
        expiring_soon=expiring_soon,
    )

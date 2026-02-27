"""Pydantic schemas for UserDocument API (Phase 21 — User Extensibility)."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Enum literals (mirrors database ENUM values)
# ---------------------------------------------------------------------------

DocumentCategory = Literal[
    "PERMIT",
    "INSURANCE",
    "CONTRACT",
    "CERTIFICATION",
    "TECHNICAL_SPEC",
    "SAFETY_DOCUMENT",
    "CUSTOM",
]

VerificationStatus = Literal["pending", "verified", "rejected"]

LinkedEntityType = Literal["crew", "equipment", "location", "production"]

# Phase 26 — Document Center folder structure
DocumentFolder = Literal[
    "development",
    "pre-production",
    "production",
    "post-production",
    "delivery",
    "client-management",
]


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class UserDocumentCreate(BaseModel):
    """Create a new user document record (metadata only — file path provided by caller)."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "production_id": "PROD-2024-001",
                "shooting_day_id": "SD-001",
                "project_id": "550e8400-e29b-41d4-a716-446655440000",
                "category": "PERMIT",
                "folder": "pre-production",
                "title": "Location Permit - Downtown Studio",
                "file_path": "/uploads/documents/permits/downtown_permit_2024.pdf",
                "file_type": "application/pdf",
                "file_size": 1048576,
                "uploaded_by": "producer@studiocorp.com",
                "uploaded_by_id": "550e8400-e29b-41d4-a716-446655440001",
                "linked_entity_type": "location",
                "linked_entity_id": "550e8400-e29b-41d4-a716-446655440000",
                "expiry_date": "2024-12-31",
                "required_for_readiness": True
            }
        }
    )

    production_id: str | None = Field(None, max_length=255)
    shooting_day_id: str | None = Field(None, max_length=255)
    project_id: uuid.UUID | None = None
    category: DocumentCategory
    folder: DocumentFolder = "pre-production"
    title: str = Field(..., min_length=1, max_length=255)
    file_path: str = Field(..., min_length=1, max_length=1024)
    file_type: str = Field(..., min_length=1, max_length=100)
    file_size: int | None = Field(None, ge=0)
    uploaded_by: str = Field(..., min_length=1, max_length=255)
    uploaded_by_id: uuid.UUID | None = None
    linked_entity_type: LinkedEntityType | None = None
    linked_entity_id: str | None = Field(None, max_length=36)
    expiry_date: date | None = None
    required_for_readiness: bool = False


class UserDocumentLink(BaseModel):
    """Link a document to an entity (crew member, equipment item, etc.)."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "linked_entity_type": "crew",
                "linked_entity_id": "550e8400-e29b-41d4-a716-446655440001"
            }
        }
    )

    linked_entity_type: LinkedEntityType
    linked_entity_id: str = Field(..., min_length=1, max_length=36)


class UserDocumentVerify(BaseModel):
    """Verify a document with optional review notes."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "verified_by": "compliance@studiocorp.com",
                "verified_by_id": "550e8400-e29b-41d4-a716-446655440001",
                "review_notes": "All signatures verified, permit valid"
            }
        }
    )

    verified_by: str = Field(..., min_length=1, max_length=255)
    verified_by_id: uuid.UUID | None = None
    review_notes: str | None = Field(None, max_length=1000)


class UserDocumentReject(BaseModel):
    """Reject a document with a reason."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "rejected_by": "compliance@studiocorp.com",
                "rejected_by_id": "550e8400-e29b-41d4-a716-446655440001",
                "reason": "Document missing required signature page"
            }
        }
    )

    rejected_by: str = Field(..., min_length=1, max_length=255)
    rejected_by_id: uuid.UUID | None = None
    reason: str | None = Field(None, max_length=1000)


class UserDocumentRequiredFlag(BaseModel):
    """Set or clear the required_for_readiness flag."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "required_for_readiness": True
            }
        }
    )

    required_for_readiness: bool


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class UserDocumentResponse(BaseModel):
    """Full document record returned from all read endpoints."""
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "production_id": "PROD-2024-001",
                "shooting_day_id": "SD-001",
                "project_id": "550e8400-e29b-41d4-a716-446655440000",
                "category": "PERMIT",
                "folder": "pre-production",
                "title": "Location Permit - Downtown Studio",
                "file_path": "/uploads/documents/permits/downtown_permit_2024.pdf",
                "file_type": "application/pdf",
                "file_size": 1048576,
                "uploaded_by": "producer@studiocorp.com",
                "uploaded_by_id": "550e8400-e29b-41d4-a716-446655440001",
                "uploaded_at": "2024-01-15T10:00:00Z",
                "version": 1,
                "linked_entity_type": "location",
                "linked_entity_id": "550e8400-e29b-41d4-a716-446655440000",
                "verification_status": "verified",
                "reviewed_by": "compliance@studiocorp.com",
                "reviewed_at": "2024-01-15T11:00:00Z",
                "review_notes": "All signatures verified",
                "expiry_date": "2024-12-31",
                "required_for_readiness": True,
                "is_expired": False,
                "is_expiring_soon": False,
                "archived_at": None,
                "storage_provider": "local",
                "storage_external_id": None,
                "has_cloud_backup": False
            }
        }
    )

    id: uuid.UUID
    production_id: str | None
    shooting_day_id: str | None
    project_id: uuid.UUID | None
    category: str
    folder: str
    title: str
    file_path: str
    file_type: str
    file_size: int | None
    uploaded_by: str
    uploaded_by_id: uuid.UUID | None
    uploaded_at: datetime
    version: int
    linked_entity_type: str | None
    linked_entity_id: str | None
    verification_status: str
    reviewed_by: str | None
    reviewed_by_id: uuid.UUID | None
    reviewed_at: datetime | None
    review_notes: str | None
    expiry_date: date | None
    required_for_readiness: bool
    is_expired: bool
    is_expiring_soon: bool
    archived_at: datetime | None
    # Phase 26 — Storage provider tracking
    storage_provider: str = "local"
    storage_external_id: str | None = None
    storage_secondary_provider: str | None = None
    storage_secondary_id: str | None = None
    
    @property
    def has_cloud_backup(self) -> bool:
        """Check if file has cloud backup (Google Drive, etc.)."""
        return self.storage_secondary_provider is not None or self.storage_provider == "google_drive"

    @classmethod
    def from_model(cls, doc: object) -> "UserDocumentResponse":
        from datetime import date as date_type
        from datetime import timedelta
        today = date_type.today()
        expired = (
            doc.expiry_date is not None and doc.expiry_date < today  # type: ignore[union-attr]
        )
        expiring_soon = (
            doc.expiry_date is not None and  # type: ignore[union-attr]
            not expired and
            doc.expiry_date <= today + timedelta(days=30)  # type: ignore[union-attr]
        )
        return cls(
            id=doc.id,  # type: ignore[arg-type]
            production_id=doc.production_id,  # type: ignore[arg-type]
            shooting_day_id=doc.shooting_day_id,  # type: ignore[arg-type]
            project_id=doc.project_id if hasattr(doc, 'project_id') else None,  # type: ignore[arg-type]
            category=doc.category,  # type: ignore[arg-type]
            folder=doc.folder if hasattr(doc, 'folder') else 'pre-production',  # type: ignore[arg-type]
            title=doc.title,  # type: ignore[arg-type]
            file_path=doc.file_path,  # type: ignore[arg-type]
            file_type=doc.file_type,  # type: ignore[arg-type]
            file_size=doc.file_size if hasattr(doc, 'file_size') else None,  # type: ignore[arg-type]
            uploaded_by=doc.uploaded_by,  # type: ignore[arg-type]
            uploaded_by_id=doc.uploaded_by_id if hasattr(doc, 'uploaded_by_id') else None,  # type: ignore[arg-type]
            uploaded_at=doc.uploaded_at,  # type: ignore[arg-type]
            version=doc.version if hasattr(doc, 'version') else 1,  # type: ignore[arg-type]
            linked_entity_type=doc.linked_entity_type,  # type: ignore[arg-type]
            linked_entity_id=doc.linked_entity_id,  # type: ignore[arg-type]
            verification_status=doc.verification_status,  # type: ignore[arg-type]
            reviewed_by=doc.reviewed_by if hasattr(doc, 'reviewed_by') else None,  # type: ignore[arg-type]
            reviewed_by_id=doc.reviewed_by_id if hasattr(doc, 'reviewed_by_id') else None,  # type: ignore[arg-type]
            reviewed_at=doc.reviewed_at if hasattr(doc, 'reviewed_at') else None,  # type: ignore[arg-type]
            review_notes=doc.review_notes if hasattr(doc, 'review_notes') else None,  # type: ignore[arg-type]
            expiry_date=doc.expiry_date,  # type: ignore[arg-type]
            required_for_readiness=doc.required_for_readiness,  # type: ignore[arg-type]
            is_expired=expired,
            is_expiring_soon=expiring_soon,
            archived_at=doc.archived_at if hasattr(doc, 'archived_at') else None,  # type: ignore[arg-type]
            storage_provider=doc.storage_provider if hasattr(doc, 'storage_provider') else 'local',  # type: ignore[arg-type]
            storage_external_id=doc.storage_external_id if hasattr(doc, 'storage_external_id') else None,  # type: ignore[arg-type]
            storage_secondary_provider=doc.storage_secondary_provider if hasattr(doc, 'storage_secondary_provider') else None,  # type: ignore[arg-type]
            storage_secondary_id=doc.storage_secondary_id if hasattr(doc, 'storage_secondary_id') else None,  # type: ignore[arg-type]
        )


class UserDocumentListResponse(BaseModel):
    """Paginated list of documents."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "documents": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440002",
                        "production_id": "PROD-2024-001",
                        "shooting_day_id": "SD-001",
                        "category": "PERMIT",
                        "title": "Location Permit - Downtown Studio",
                        "file_path": "/uploads/documents/permits/downtown_permit_2024.pdf",
                        "file_type": "application/pdf",
                        "uploaded_by": "producer@studiocorp.com",
                        "uploaded_at": "2024-01-15T10:00:00Z",
                        "linked_entity_type": "location",
                        "linked_entity_id": "550e8400-e29b-41d4-a716-446655440000",
                        "verification_status": "verified",
                        "expiry_date": "2024-12-31",
                        "required_for_readiness": True,
                        "is_expired": False
                    }
                ],
                "total": 50
            }
        }
    )

    documents: list[UserDocumentResponse]
    total: int


class StorageInfoResponse(BaseModel):
    """Storage configuration information."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "mode": "hybrid",
                "primary": "local",
                "secondary": "google_drive",
                "google_drive_enabled": True,
                "google_drive_configured": True
            }
        }
    )
    
    mode: str
    primary: str
    secondary: str | None
    google_drive_enabled: bool = False
    google_drive_configured: bool = False

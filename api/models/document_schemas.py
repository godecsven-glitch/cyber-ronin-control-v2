"""Pydantic request/response schemas for the document system (Phase 20)."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# EDITABLE BLOCK — REQUEST
# ============================================================================

class EditBlockRequest(BaseModel):
    """Edit a STRUCTURED_EDITABLE_BLOCK field."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "value": "Updated call time: 06:30 AM",
                "edited_by": "producer@studiocorp.com"
            }
        }
    )

    value: str = Field(..., description="New content for the block")
    edited_by: str | None = Field(
        None, description="Identity of the editor (username or API key label)"
    )


# ============================================================================
# EDITABLE BLOCK — RESPONSE
# ============================================================================

class EditableBlockResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "call_sheet_id": "550e8400-e29b-41d4-a716-446655440001",
                "field_id": "general_call_time",
                "current_value": "Updated call time: 06:30 AM",
                "previous_value": "Call time: 07:00 AM",
                "edited_by": "producer@studiocorp.com",
                "edited_at": "2024-01-15T10:30:00Z",
                "revision_number": 3
            }
        }
    )

    id: uuid.UUID
    call_sheet_id: uuid.UUID
    field_id: str
    current_value: str
    previous_value: str | None
    edited_by: str | None
    edited_at: datetime
    revision_number: int


# ============================================================================
# AI SUGGESTION — REQUEST
# ============================================================================

class AISuggestionCreate(BaseModel):
    """Submit an AI-generated suggestion for a field (status=pending)."""
    model_config = ConfigDict(
        json_schema_extra={
                "example": {
                "ai_generated_value": "Recommended catering vendor: Gourmet Productions"
            }
        }
    )

    ai_generated_value: str = Field(
        ..., description="Raw AI-generated content. Must be reviewed before use."
    )


class AISuggestionApprove(BaseModel):
    """Approve an AI suggestion, optionally with an edited value."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "approved_value": "Catering: Gourmet Productions LLC",
                "reviewed_by": "producer@studiocorp.com"
            }
        }
    )

    approved_value: str | None = Field(
        None,
        description="Edited value. Defaults to ai_generated_value if omitted.",
    )
    reviewed_by: str | None = Field(None, description="Identity of the reviewer")


class AISuggestionReject(BaseModel):
    """Reject an AI suggestion."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "reviewed_by": "producer@studiocorp.com"
            }
        }
    )

    reviewed_by: str | None = None


# ============================================================================
# AI SUGGESTION — RESPONSE
# ============================================================================

class AISuggestionResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "call_sheet_id": "550e8400-e29b-41d4-a716-446655440001",
                "field_id": "catering_notes",
                "ai_generated_value": "Recommended catering vendor: Gourmet Productions",
                "approved_value": None,
                "status": "pending",
                "created_at": "2024-01-15T09:00:00Z",
                "reviewed_at": None,
                "reviewed_by": None
            }
        }
    )

    id: uuid.UUID
    call_sheet_id: uuid.UUID
    field_id: str
    ai_generated_value: str
    approved_value: str | None
    status: Literal["pending", "approved", "rejected"]
    created_at: datetime
    reviewed_at: datetime | None
    reviewed_by: str | None


# ============================================================================
# DOCUMENT RENDER / SNAPSHOT — RESPONSE
# ============================================================================

class DocumentRenderResponse(BaseModel):
    """Response from a render operation."""
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "snapshot_id": "550e8400-e29b-41d4-a716-446655440003",
                "call_sheet_id": "550e8400-e29b-41d4-a716-446655440001",
                "version": 5,
                "version_display": "v5",
                "created_at": "2024-01-15T14:00:00Z",
                "html_available": True
            }
        }
    )

    snapshot_id: uuid.UUID
    call_sheet_id: uuid.UUID
    version: int
    version_display: str
    created_at: datetime
    html_available: bool


class VersionHistoryItem(BaseModel):
    """Single entry in the version history list."""
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "snapshot_id": "550e8400-e29b-41d4-a716-446655440003",
                "version": 5,
                "created_at": "2024-01-15T14:00:00Z",
                "has_html": True
            }
        }
    )

    snapshot_id: uuid.UUID
    version: int
    created_at: datetime
    has_html: bool


# ============================================================================
# OVERRIDE — REQUEST
# ============================================================================

class OverrideFlagClear(BaseModel):
    """Clear the override flag after resolving the conflict."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "resolution_note": "Conflict resolved - verified with location manager"
            }
        }
    )

    resolution_note: str = Field(
        ..., description="Description of how the conflict was resolved"
    )

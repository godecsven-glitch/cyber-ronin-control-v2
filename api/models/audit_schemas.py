"""Pydantic schemas for audit log API responses (Phase 23D).

Phase 23E: added created_at_formatted (TimestampSchema) — UTC + local + timezone.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from api.models.timestamp_schemas import TimestampSchema
from core.timezone import format_timestamp


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "actor_id": "550e8400-e29b-41d4-a716-446655440002",
                "action_type": "call_sheet_locked",
                "entity_type": "call_sheet",
                "entity_id": "550e8400-e29b-41d4-a716-446655440003",
                "metadata_json": {
                    "version": 3,
                    "locked_by": "producer@studiocorp.com"
                },
                "created_at": "2024-01-15T10:30:00Z",
                "created_at_formatted": {
                    "utc": "2024-01-15T10:30:00+00:00",
                    "local": "2024-01-15T11:30:00+01:00",
                    "timezone": "Europe/Berlin"
                }
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID
    actor_id: Optional[uuid.UUID]
    action_type: str
    entity_type: str
    entity_id: uuid.UUID
    metadata_json: dict
    created_at: datetime
    created_at_formatted: TimestampSchema

    @classmethod
    def from_model(cls, row, timezone_str: str = "UTC") -> "AuditLogResponse":
        """Construct from ORM AuditLog row with optional timezone formatting."""
        return cls(
            id=row.id,
            org_id=row.org_id,
            actor_id=row.actor_id,
            action_type=row.action_type,
            entity_type=row.entity_type,
            entity_id=row.entity_id,
            metadata_json=row.metadata_json,
            created_at=row.created_at,
            created_at_formatted=TimestampSchema(
                **format_timestamp(row.created_at, timezone_str)
            ),
        )


class AuditLogListResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "org_id": "550e8400-e29b-41d4-a716-446655440001",
                        "actor_id": "550e8400-e29b-41d4-a716-446655440002",
                        "action_type": "call_sheet_locked",
                        "entity_type": "call_sheet",
                        "entity_id": "550e8400-e29b-41d4-a716-446655440003",
                        "metadata_json": {"version": 3},
                        "created_at": "2024-01-15T10:30:00Z",
                        "created_at_formatted": {
                            "utc": "2024-01-15T10:30:00+00:00",
                            "local": "2024-01-15T11:30:00+01:00",
                            "timezone": "Europe/Berlin"
                        }
                    }
                ],
                "total": 150,
                "page": 1,
                "page_size": 20
            }
        }
    )

    items: list[AuditLogResponse]
    total: int
    page: int
    page_size: int


# ── Phase 26B — Unified event response ──────────────────────────────────────


class UnifiedEventResponse(BaseModel):
    """Normalised event row spanning AuditLog + CallSheetEvent."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "created_at": "2024-01-15T10:30:00Z",
                "actor_id": "550e8400-e29b-41d4-a716-446655440002",
                "action": "call_sheet_locked",
                "object_type": "call_sheet",
                "object_id": "550e8400-e29b-41d4-a716-446655440003",
                "details": {
                    "version": 3,
                    "locked_by": "producer@studiocorp.com"
                },
                "source": "audit_log"
            }
        }
    )

    id: str
    created_at: datetime
    actor_id: Optional[str] = None
    action: str
    object_type: str
    object_id: str
    details: dict
    source: str  # "audit_log" | "call_sheet_event"


class UnifiedEventListResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "created_at": "2024-01-15T10:30:00Z",
                        "actor_id": "550e8400-e29b-41d4-a716-446655440002",
                        "action": "call_sheet_locked",
                        "object_type": "call_sheet",
                        "object_id": "550e8400-e29b-41d4-a716-446655440003",
                        "details": {"version": 3},
                        "source": "audit_log"
                    }
                ],
                "total": 200,
                "page": 1,
                "page_size": 20
            }
        }
    )

    items: list[UnifiedEventResponse]
    total: int
    page: int
    page_size: int

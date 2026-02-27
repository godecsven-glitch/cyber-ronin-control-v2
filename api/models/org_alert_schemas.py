"""Pydantic schemas for Phase 23C — Org Alert Lifecycle.

OrgAlertResponse          — single alert row
OrgAlertListResponse      — paginated list
AlertAcknowledgeRequest   — POST body for acknowledgment

Phase 23E: added trigger_timestamp_formatted and ack_timestamp_formatted
           (TimestampSchema) — UTC + local + timezone.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from api.models.timestamp_schemas import TimestampSchema
from core.timezone import format_timestamp


class OrgAlertResponse(BaseModel):
    """Serialised view of a single OrgAlert row."""
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "previous_score": 75.0,
                "current_score": 62.5,
                "severity": "high",
                "reason": "Multiple projects missing location permits",
                "metadata": {
                    "affected_projects": ["PROD-001", "PROD-002"],
                    "alert_type": "readiness_drop"
                },
                "trigger_timestamp_utc": "2024-01-15T14:30:00Z",
                "trigger_timestamp_formatted": {
                    "utc": "2024-01-15T14:30:00+00:00",
                    "local": "2024-01-15T15:30:00+01:00",
                    "timezone": "Europe/Berlin"
                },
                "acknowledged": False,
                "acknowledged_by": None,
                "ack_timestamp_utc": None,
                "ack_timestamp_formatted": None,
                "mitigation_note": None
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID
    previous_score: float
    current_score: float
    severity: str
    reason: str
    metadata: dict
    trigger_timestamp_utc: datetime
    trigger_timestamp_formatted: TimestampSchema
    acknowledged: bool
    acknowledged_by: Optional[str]
    ack_timestamp_utc: Optional[datetime]
    ack_timestamp_formatted: Optional[TimestampSchema]
    mitigation_note: Optional[str]

    @classmethod
    def from_model(cls, row, timezone_str: str = "UTC") -> "OrgAlertResponse":
        ack_formatted: Optional[TimestampSchema] = None
        if row.ack_timestamp_utc is not None:
            ack_formatted = TimestampSchema(
                **format_timestamp(row.ack_timestamp_utc, timezone_str)
            )

        return cls(
            id=row.id,
            org_id=row.org_id,
            previous_score=row.previous_score,
            current_score=row.current_score,
            severity=row.severity,
            reason=row.reason,
            metadata=row.metadata_json,
            trigger_timestamp_utc=row.trigger_timestamp_utc,
            trigger_timestamp_formatted=TimestampSchema(
                **format_timestamp(row.trigger_timestamp_utc, timezone_str)
            ),
            acknowledged=row.ack_timestamp_utc is not None,
            acknowledged_by=row.acknowledged_by,
            ack_timestamp_utc=row.ack_timestamp_utc,
            ack_timestamp_formatted=ack_formatted,
            mitigation_note=row.mitigation_note,
        )


class OrgAlertListResponse(BaseModel):
    """Paginated list of org alerts (DESC by trigger_timestamp_utc)."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "org_id": "550e8400-e29b-41d4-a716-446655440001",
                        "previous_score": 75.0,
                        "current_score": 62.5,
                        "severity": "high",
                        "reason": "Multiple projects missing location permits",
                        "metadata": {"alert_type": "readiness_drop"},
                        "trigger_timestamp_utc": "2024-01-15T14:30:00Z",
                        "trigger_timestamp_formatted": {
                            "utc": "2024-01-15T14:30:00+00:00",
                            "local": "2024-01-15T15:30:00+01:00",
                            "timezone": "Europe/Berlin"
                        },
                        "acknowledged": True,
                        "acknowledged_by": "admin@studiocorp.com",
                        "ack_timestamp_utc": "2024-01-15T15:00:00Z",
                        "ack_timestamp_formatted": {
                            "utc": "2024-01-15T15:00:00+00:00",
                            "local": "2024-01-15T16:00:00+01:00",
                            "timezone": "Europe/Berlin"
                        },
                        "mitigation_note": "Contacted location managers, permits in progress"
                    }
                ],
                "total": 25,
                "page": 1,
                "page_size": 10
            }
        }
    )

    items: list[OrgAlertResponse]
    total: int
    page: int
    page_size: int


class AlertAcknowledgeRequest(BaseModel):
    """Body for POST /orgs/{org_id}/alerts/{alert_id}/acknowledge.

    note is optional — stored as mitigation_note on the alert.
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "note": "Contacted location managers, permits in progress"
            }
        }
    )

    note: Optional[str] = None

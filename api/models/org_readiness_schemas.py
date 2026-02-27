"""Pydantic schemas for Phase 23B — Org Readiness Index.

OrgReadinessSnapshotResponse  — single snapshot (used for calculate + latest)
OrgReadinessHistoryResponse   — paginated list of snapshots
OrgReadinessTrendResponse     — delta between last two snapshots

Phase 23E: added calculated_at_formatted (TimestampSchema) — UTC + local + timezone.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from api.models.timestamp_schemas import TimestampSchema
from core.timezone import format_timestamp


class OrgReadinessSnapshotResponse(BaseModel):
    """Serialised view of a single OrgReadinessSnapshot row.

    Field mapping from ORM:
      readiness_score → score (rounded to int)
      timestamp_utc   → calculated_at
      breakdown_json  → breakdown
    """
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "score": 87,
                "state": "GREEN",
                "project_count": 12,
                "breakdown": {
                    "crew_readiness": 92,
                    "equipment_readiness": 85,
                    "location_readiness": 88,
                    "document_readiness": 95,
                    "budget_readiness": 78
                },
                "calculated_at": "2024-01-15T08:00:00Z",
                "calculated_at_formatted": {
                    "utc": "2024-01-15T08:00:00+00:00",
                    "local": "2024-01-15T09:00:00+01:00",
                    "timezone": "Europe/Berlin"
                },
                "calculation_version": "2.1.0"
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID
    score: int
    state: str  # GREEN | YELLOW | RED
    project_count: int
    breakdown: dict
    calculated_at: datetime
    calculated_at_formatted: TimestampSchema
    calculation_version: str

    @classmethod
    def from_model(cls, row, timezone_str: str = "UTC") -> "OrgReadinessSnapshotResponse":
        return cls(
            id=row.id,
            org_id=row.org_id,
            score=round(row.readiness_score),
            state=row.state,
            project_count=row.project_count,
            breakdown=row.breakdown_json,
            calculated_at=row.timestamp_utc,
            calculated_at_formatted=TimestampSchema(
                **format_timestamp(row.timestamp_utc, timezone_str)
            ),
            calculation_version=row.calculation_version,
        )


class OrgReadinessHistoryResponse(BaseModel):
    """Paginated list of org readiness snapshots (DESC by calculated_at)."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "org_id": "550e8400-e29b-41d4-a716-446655440001",
                        "score": 87,
                        "state": "GREEN",
                        "project_count": 12,
                        "breakdown": {
                            "crew_readiness": 92,
                            "equipment_readiness": 85
                        },
                        "calculated_at": "2024-01-15T08:00:00Z",
                        "calculated_at_formatted": {
                            "utc": "2024-01-15T08:00:00+00:00",
                            "local": "2024-01-15T09:00:00+01:00",
                            "timezone": "Europe/Berlin"
                        },
                        "calculation_version": "2.1.0"
                    }
                ],
                "total": 100,
                "page": 1,
                "page_size": 20
            }
        }
    )

    items: list[OrgReadinessSnapshotResponse]
    total: int
    page: int
    page_size: int


class OrgReadinessTrendResponse(BaseModel):
    """Trend between the two most recent snapshots.

    previous_score and delta are None when fewer than two snapshots exist.
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "current_score": 87,
                "previous_score": 82,
                "delta": 5,
                "state": "GREEN",
                "previous_state": "YELLOW"
            }
        }
    )

    current_score: int
    previous_score: Optional[int]
    delta: Optional[int]
    state: str
    previous_state: Optional[str]

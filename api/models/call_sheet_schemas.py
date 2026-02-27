"""Pydantic request/response schemas for call sheet endpoints."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class CallSheetCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "production_id": "PROD-2024-001",
                "shooting_day_id": "SD-001"
            }
        }
    )

    production_id: str = Field(..., min_length=1)
    shooting_day_id: str = Field(..., min_length=1)


class CrewMemberCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Sarah Johnson",
                "role": "Director of Photography",
                "department": "camera",
                "is_department_head": True,
                "contract_signed": True
            }
        }
    )

    name: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    department: str = Field(..., min_length=1)
    is_department_head: bool = False
    contract_signed: bool = False


class EquipmentCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "ARRI Alexa Mini LF",
                "category": "camera",
                "assigned": True,
                "conflict_flag": False
            }
        }
    )

    name: str = Field(..., min_length=1)
    category: str | None = None
    assigned: bool = False
    conflict_flag: bool = False


class RiskCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "description": "Stunt sequence requires safety briefing",
                "severity": "high",
                "status": "open"
            }
        }
    )

    description: str = Field(..., min_length=1)
    severity: Literal["low", "medium", "high"]
    status: Literal["open", "resolved"] = "open"


class LocationCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Downtown Studio - Stage A",
                "permit_status": "approved",
                "insurance_verified": True,
                "compliance_status": "compliant"
            }
        }
    )

    name: str = Field(..., min_length=1)
    permit_status: Literal["pending", "approved", "denied"] = "pending"
    insurance_verified: bool = False
    compliance_status: Literal["compliant", "non_compliant", "pending"] = "pending"


class BudgetUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "budget_total": 150000.00,
                "budget_spent": 45000.00
            }
        }
    )

    budget_total: Decimal = Field(..., gt=0)
    budget_spent: Decimal = Field(..., ge=0)


# ============================================================================
# RESPONSE SCHEMAS
# ============================================================================

class CrewMemberResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "Sarah Johnson",
                "role": "Director of Photography",
                "department": "camera",
                "is_department_head": True,
                "contract_signed": True
            }
        }
    )

    id: uuid.UUID
    name: str
    role: str
    department: str
    is_department_head: bool
    contract_signed: bool


class EquipmentResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "name": "ARRI Alexa Mini LF",
                "category": "camera",
                "assigned": True,
                "conflict_flag": False
            }
        }
    )

    id: uuid.UUID
    name: str
    category: str | None
    assigned: bool
    conflict_flag: bool


class RiskResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "description": "Stunt sequence requires safety briefing",
                "severity": "high",
                "status": "open"
            }
        }
    )

    id: uuid.UUID
    description: str
    severity: str
    status: str


class LocationResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440003",
                "name": "Downtown Studio - Stage A",
                "permit_status": "approved",
                "insurance_verified": True,
                "compliance_status": "compliant"
            }
        }
    )

    id: uuid.UUID
    name: str
    permit_status: str
    insurance_verified: bool
    compliance_status: str


class ReadinessScoreResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "readiness_score": 85.5,
                "is_ready": True,
                "sub_scores": {
                    "crew": 90.0,
                    "equipment": 80.0,
                    "location": 95.0,
                    "budget": 75.0,
                    "documents": 88.0
                },
                "computed_at": "2024-01-15T08:30:00Z",
                "threshold": 70.0
            }
        }
    )

    readiness_score: float
    is_ready: bool
    sub_scores: dict[str, float]
    computed_at: datetime
    threshold: float = 70.0


class CallSheetResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440004",
                "production_id": "PROD-2024-001",
                "shooting_day_id": "SD-001",
                "generated_at": "2024-01-15T08:30:00Z",
                "published": True,
                "version": 3,
                "org_id": "550e8400-e29b-41d4-a716-446655440005",
                "project_id": "550e8400-e29b-41d4-a716-446655440006",
                "generated_from_milestone_id": "550e8400-e29b-41d4-a716-446655440007",
                "cs_status": "locked",
                "shoot_date": "2024-02-01",
                "locked_at": "2024-01-20T10:00:00Z",
                "sent_at": "2024-01-20T10:05:00Z",
                "pdf_path": "/storage/callsheets/PROD-2024-001-v3.pdf",
                "html_content": "<html>...</html>",
                "budget_total": 150000.00,
                "budget_spent": 45000.00,
                "readiness_snapshot": {
                    "score": 85.5,
                    "is_ready": True
                },
                "crew": [],
                "equipment": [],
                "risks": [],
                "location": None
            }
        }
    )

    id: uuid.UUID
    production_id: str
    shooting_day_id: str
    generated_at: datetime
    published: bool
    version: int
    # Engine / lifecycle fields
    org_id: uuid.UUID | None = None
    project_id: uuid.UUID | None = None
    generated_from_milestone_id: uuid.UUID | None = None
    cs_status: str | None = None
    shoot_date: str | None = None
    locked_at: datetime | None = None
    sent_at: datetime | None = None
    pdf_path: str | None = None
    html_content: str | None = None
    # Budget
    budget_total: Decimal | None
    budget_spent: Decimal | None
    readiness_snapshot: dict | None
    crew: list[CrewMemberResponse] = []
    equipment: list[EquipmentResponse] = []
    risks: list[RiskResponse] = []
    location: LocationResponse | None = None


class SnapshotResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440008",
                "call_sheet_id": "550e8400-e29b-41d4-a716-446655440004",
                "version": 3,
                "readiness_snapshot": {
                    "score": 85.5,
                    "is_ready": True,
                    "sub_scores": {
                        "crew": 90.0,
                        "equipment": 80.0
                    }
                },
                "created_at": "2024-01-15T08:30:00Z"
            }
        }
    )

    id: uuid.UUID
    call_sheet_id: uuid.UUID
    version: int
    readiness_snapshot: dict
    created_at: datetime


# ============================================================================
# PHASE 25B — CALL SHEET ENGINE SCHEMAS
# ============================================================================

class GenerateCallSheetRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "milestone_id": "550e8400-e29b-41d4-a716-446655440007",
                "shoot_date": "2024-02-01",
                "general_call_time": "06:00",
                "notes": "Early call for lighting setup"
            }
        }
    )

    milestone_id: uuid.UUID
    shoot_date: str = Field(..., description="ISO date string YYYY-MM-DD")
    general_call_time: str | None = Field(None, description="e.g. '06:00'")
    notes: str | None = None


CallSheetStatusLiteral = Literal["draft", "locked", "sent"]


class CallSheetEngineResponse(BaseModel):
    """Lightweight engine view: identity + status fields only."""
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440004",
                "org_id": "550e8400-e29b-41d4-a716-446655440005",
                "project_id": "550e8400-e29b-41d4-a716-446655440006",
                "generated_from_milestone_id": "550e8400-e29b-41d4-a716-446655440007",
                "version": 3,
                "cs_status": "locked",
                "shoot_date": "2024-02-01",
                "production_id": "PROD-2024-001",
                "shooting_day_id": "SD-001",
                "generated_at": "2024-01-15T08:30:00Z",
                "locked_at": "2024-01-20T10:00:00Z",
                "sent_at": "2024-01-20T10:05:00Z",
                "pdf_path": "/storage/callsheets/PROD-2024-001-v3.pdf"
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID | None
    project_id: uuid.UUID | None
    generated_from_milestone_id: uuid.UUID | None
    version: int
    cs_status: str | None
    shoot_date: str | None
    production_id: str
    shooting_day_id: str
    generated_at: datetime
    locked_at: datetime | None
    sent_at: datetime | None
    pdf_path: str | None

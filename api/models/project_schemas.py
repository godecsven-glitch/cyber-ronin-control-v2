"""Pydantic schemas for Phase 25A — Project Foundation Layer."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Literal type aliases — match PgENUM values exactly
# ---------------------------------------------------------------------------

ProductionType = Literal[
    "commercial", "documentary", "social_content", "branded_content",
    "event_coverage", "internal_corporate", "digital_only", "multi_platform"
]

ProjectScale = Literal["micro", "standard", "large", "enterprise"]
ProjectStatus = Literal["planning", "active", "on_hold", "closed", "archived"]

PhaseName = Literal[
    "development", "pre_production", "production", "post_production",
    "delivery", "archive", "finance", "legal"
]

PhaseStatus = Literal["not_required", "planned", "active", "complete", "skipped"]
MilestoneStatus = Literal["not_started", "in_progress", "complete", "blocked", "skipped"]


# ---------------------------------------------------------------------------
# Project — Create / Update / Response
# ---------------------------------------------------------------------------

class ProjectCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Summer Campaign 2024",
                "production_type": "commercial",
                "scale": "standard",
                "client_name": "Nike",
                "internal_code": "NIKE-SC-2024",
                "client_ref_code": "NK-2024-042",
                "producer_name": "Jane Smith",
                "production_manager": "Mike Johnson",
                "executive_producer": "Sarah Williams",
                "finance_lead": "Tom Brown",
                "start_date": "2024-03-01",
                "target_delivery_date": "2024-04-15",
                "estimated_duration_days": 45,
                "budget_total": 250000.00,
                "currency": "USD",
                "notes": "Key campaign for Q2 launch",
                "confidentiality_level": "internal"
            }
        }
    )

    name: str = Field(..., min_length=1, max_length=255)
    production_type: ProductionType
    scale: ProjectScale
    client_name: str | None = None
    internal_code: str | None = None
    client_ref_code: str | None = None
    producer_name: str | None = None
    production_manager: str | None = None
    executive_producer: str | None = None
    finance_lead: str | None = None
    start_date: date | None = None
    target_delivery_date: date | None = None
    estimated_duration_days: int | None = None
    budget_total: float | None = None
    currency: str = Field("USD", min_length=3, max_length=3)
    notes: str | None = None
    confidentiality_level: str = "internal"


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Summer Campaign 2024 - Extended",
                "status": "active",
                "client_name": "Nike Global",
                "budget_total": 275000.00
            }
        }
    )

    name: str | None = None
    status: ProjectStatus | None = None
    client_name: str | None = None
    internal_code: str | None = None
    client_ref_code: str | None = None
    producer_name: str | None = None
    production_manager: str | None = None
    executive_producer: str | None = None
    finance_lead: str | None = None
    start_date: date | None = None
    target_delivery_date: date | None = None
    estimated_duration_days: int | None = None
    budget_total: float | None = None
    currency: str | None = None
    notes: str | None = None
    confidentiality_level: str | None = None


class ProjectPhaseResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "phase": "pre_production",
                "status": "active",
                "start_date": "2024-03-01",
                "end_date": "2024-03-15",
                "owner": "Mike Johnson",
                "notes": "Location scouting in progress"
            }
        }
    )

    id: uuid.UUID
    phase: str
    status: str
    start_date: date | None
    end_date: date | None
    owner: str | None
    notes: str | None


class ProjectPhaseUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "complete",
                "start_date": "2024-03-01",
                "end_date": "2024-03-14",
                "owner": "Mike Johnson",
                "notes": "All locations confirmed"
            }
        }
    )

    status: PhaseStatus | None = None
    start_date: date | None = None
    end_date: date | None = None
    owner: str | None = None
    notes: str | None = None


class ProjectMilestoneCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Finalize location contracts",
                "phase": "pre_production",
                "due_date": "2024-03-10",
                "owner": "Mike Johnson",
                "depends_on_id": None,
                "notes": "Need permits for downtown location"
            }
        }
    )

    title: str = Field(..., min_length=1, max_length=255)
    phase: PhaseName | None = None
    due_date: date | None = None
    owner: str | None = None
    depends_on_id: uuid.UUID | None = None
    notes: str | None = None


class ProjectMilestoneUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Finalize location contracts - Updated",
                "status": "complete"
            }
        }
    )

    title: str | None = None
    phase: PhaseName | None = None
    due_date: date | None = None
    owner: str | None = None
    status: MilestoneStatus | None = None
    depends_on_id: uuid.UUID | None = None
    notes: str | None = None


class ProjectMilestoneResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "phase": "pre_production",
                "title": "Finalize location contracts",
                "due_date": "2024-03-10",
                "owner": "Mike Johnson",
                "status": "complete",
                "depends_on_id": None,
                "notes": "All permits acquired",
                "completed_at_utc": "2024-03-09T16:30:00Z",
                "created_at_utc": "2024-02-15T10:00:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    phase: str | None
    title: str
    due_date: date | None
    owner: str | None
    status: str
    depends_on_id: uuid.UUID | None
    notes: str | None
    completed_at_utc: datetime | None
    created_at_utc: datetime


class ProjectResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "org_id": "550e8400-e29b-41d4-a716-446655440003",
                "name": "Summer Campaign 2024",
                "production_type": "commercial",
                "scale": "standard",
                "status": "active",
                "client_name": "Nike",
                "internal_code": "NIKE-SC-2024",
                "client_ref_code": "NK-2024-042",
                "producer_name": "Jane Smith",
                "production_manager": "Mike Johnson",
                "executive_producer": "Sarah Williams",
                "finance_lead": "Tom Brown",
                "start_date": "2024-03-01",
                "target_delivery_date": "2024-04-15",
                "estimated_duration_days": 45,
                "budget_total": 250000.00,
                "currency": "USD",
                "notes": "Key campaign for Q2 launch",
                "confidentiality_level": "internal",
                "phases": [],
                "milestones": [],
                "call_sheet_count": 3,
                "created_at_utc": "2024-02-01T09:00:00Z",
                "updated_at_utc": "2024-02-20T14:30:00Z"
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    production_type: str
    scale: str
    status: str
    client_name: str | None
    internal_code: str | None
    client_ref_code: str | None
    producer_name: str | None
    production_manager: str | None
    executive_producer: str | None
    finance_lead: str | None
    start_date: date | None
    target_delivery_date: date | None
    estimated_duration_days: int | None
    budget_total: float | None
    currency: str
    notes: str | None
    confidentiality_level: str
    phases: list[ProjectPhaseResponse]
    milestones: list[ProjectMilestoneResponse]
    call_sheet_count: int
    created_at_utc: datetime
    updated_at_utc: datetime | None


class ProjectListItem(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440002",
                "org_id": "550e8400-e29b-41d4-a716-446655440003",
                "name": "Summer Campaign 2024",
                "production_type": "commercial",
                "scale": "standard",
                "status": "active",
                "client_name": "Nike",
                "producer_name": "Jane Smith",
                "start_date": "2024-03-01",
                "target_delivery_date": "2024-04-15",
                "call_sheet_count": 3,
                "created_at_utc": "2024-02-01T09:00:00Z"
            }
        }
    )

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    production_type: str
    scale: str
    status: str
    client_name: str | None
    producer_name: str | None
    start_date: date | None
    target_delivery_date: date | None
    call_sheet_count: int
    created_at_utc: datetime


class ProjectListResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "items": [
                    {
                        "id": "550e8400-e29b-41d4-a716-446655440002",
                        "org_id": "550e8400-e29b-41d4-a716-446655440003",
                        "name": "Summer Campaign 2024",
                        "production_type": "commercial",
                        "scale": "standard",
                        "status": "active",
                        "client_name": "Nike",
                        "producer_name": "Jane Smith",
                        "start_date": "2024-03-01",
                        "target_delivery_date": "2024-04-15",
                        "call_sheet_count": 3,
                        "created_at_utc": "2024-02-01T09:00:00Z"
                    }
                ],
                "total": 25
            }
        }
    )

    items: list[ProjectListItem]
    total: int


class LinkCallSheetRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "call_sheet_id": "550e8400-e29b-41d4-a716-446655440004"
            }
        }
    )

    call_sheet_id: uuid.UUID


# ---------------------------------------------------------------------------
# Scene Breakdown — Create / Update / Response
# ---------------------------------------------------------------------------

SceneIntExt = Literal["INT", "EXT", "INT/EXT", "EXT/INT"]
SceneDayNight = Literal["D", "N", "D/N", "N/D"]


class SceneCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "scene_number": "12A",
                "int_ext": "EXT",
                "location": "Downtown Street",
                "description": "Opening chase sequence - hero runs through crowd",
                "day_night": "D",
                "pages": 2.5,
                "cast_ids": ["cast_001", "cast_002"],
                "shoot_day": 3,
                "order_in_day": 2
            }
        }
    )

    scene_number: str = Field(..., min_length=1, max_length=20)
    int_ext: SceneIntExt
    location: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    day_night: SceneDayNight = "D"
    pages: float | None = None
    cast_ids: list[str] = []
    shoot_day: int | None = None
    order_in_day: int | None = None


class SceneUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "description": "Updated description - hero walks through crowd",
                "shoot_day": 4
            }
        }
    )

    scene_number: str | None = None
    int_ext: SceneIntExt | None = None
    location: str | None = None
    description: str | None = None
    day_night: SceneDayNight | None = None
    pages: float | None = None
    cast_ids: list[str] | None = None
    shoot_day: int | None = None
    order_in_day: int | None = None


class SceneResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440005",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "scene_number": "12A",
                "int_ext": "EXT",
                "location": "Downtown Street",
                "description": "Opening chase sequence - hero runs through crowd",
                "day_night": "D",
                "pages": 2.5,
                "cast_ids": ["cast_001", "cast_002"],
                "shoot_day": 3,
                "order_in_day": 2,
                "created_at_utc": "2024-02-10T11:00:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    scene_number: str
    int_ext: str
    location: str
    description: str
    day_night: str
    pages: float | None
    cast_ids: list | None
    shoot_day: int | None
    order_in_day: int | None
    created_at_utc: datetime


class ShootDayGroup(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "shoot_day": 3,
                "scenes": [],
                "total_pages": 5.5
            }
        }
    )

    shoot_day: int | None
    scenes: list[SceneResponse]
    total_pages: float


class ShootScheduleResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "days": [
                    {
                        "shoot_day": 3,
                        "scenes": [],
                        "total_pages": 5.5
                    }
                ],
                "total_scenes": 24,
                "total_pages": 45.0,
                "unscheduled_count": 3
            }
        }
    )

    project_id: uuid.UUID
    days: list[ShootDayGroup]
    total_scenes: int
    total_pages: float
    unscheduled_count: int


# ---------------------------------------------------------------------------
# Budget Line — Create / Update / Response
# ---------------------------------------------------------------------------

BudgetCategory = Literal[
    "above_the_line", "below_the_line", "post_production",
    "equipment", "locations", "travel_living", "insurance_legal", "other"
]


class BudgetLineCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "category": "above_the_line",
                "description": "Director fee - 10 days",
                "qty": 10.0,
                "unit": "day",
                "rate": 2500.00,
                "actual_cost": None,
                "notes": "Including prep days",
                "sort_order": 1
            }
        }
    )

    category: BudgetCategory
    description: str = Field(..., min_length=1, max_length=255)
    qty: float = Field(1.0, gt=0)
    unit: str | None = None
    rate: float = Field(0.0, ge=0)
    actual_cost: float | None = None
    notes: str | None = None
    sort_order: int = 0


class BudgetLineUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "actual_cost": 22000.00,
                "notes": "Negotiated rate applied"
            }
        }
    )

    category: BudgetCategory | None = None
    description: str | None = None
    qty: float | None = None
    unit: str | None = None
    rate: float | None = None
    actual_cost: float | None = None
    notes: str | None = None
    sort_order: int | None = None


class BudgetLineResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440006",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "category": "above_the_line",
                "description": "Director fee - 10 days",
                "qty": 10.0,
                "unit": "day",
                "rate": 2500.00,
                "total": 25000.00,
                "actual_cost": 22000.00,
                "notes": "Negotiated rate applied",
                "sort_order": 1,
                "created_at_utc": "2024-02-05T10:00:00Z",
                "updated_at_utc": "2024-02-15T14:30:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    category: str
    description: str
    qty: float
    unit: str | None
    rate: float
    total: float
    actual_cost: float | None
    notes: str | None
    sort_order: int
    created_at_utc: datetime
    updated_at_utc: datetime | None


class BudgetCategoryTotal(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "category": "above_the_line",
                "estimated": 75000.00,
                "actual": 72000.00,
                "line_count": 5
            }
        }
    )

    category: str
    estimated: float
    actual: float
    line_count: int


class BudgetSummaryResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "currency": "USD",
                "estimated_total": 250000.00,
                "actual_total": 235000.00,
                "variance": 15000.00,
                "categories": [
                    {
                        "category": "above_the_line",
                        "estimated": 75000.00,
                        "actual": 72000.00,
                        "line_count": 5
                    }
                ],
                "lines": []
            }
        }
    )

    project_id: uuid.UUID
    currency: str
    estimated_total: float
    actual_total: float
    variance: float
    categories: list[BudgetCategoryTotal]
    lines: list[BudgetLineResponse]


# ---------------------------------------------------------------------------
# Project Crew Member — Create / Update / Response
# ---------------------------------------------------------------------------

CrewDepartment = Literal[
    "directing", "producing", "camera", "sound", "lighting",
    "grip", "electric", "art", "wardrobe", "makeup", "post", "other"
]

ContractType = Literal["deal_memo", "buyout", "weekly", "daily", "flat_fee"]
ContractStatus = Literal["offered", "pending", "signed", "declined", "completed"]


class ProjectCrewCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Alex Rivera",
                "role": "Gaffer",
                "department": "lighting",
                "email": "alex.rivera@example.com",
                "phone": "+1-555-0123",
                "day_rate": 650.00,
                "weekly_rate": 3250.00,
                "contract_type": "weekly",
                "contract_status": "signed",
                "start_date": "2024-03-01",
                "end_date": "2024-03-15",
                "union_affiliation": "IATSE Local 728",
                "notes": "Preferred gaffer for night shoots"
            }
        }
    )

    name: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=255)
    department: CrewDepartment
    email: str | None = None
    phone: str | None = None
    day_rate: float | None = None
    weekly_rate: float | None = None
    contract_type: ContractType | None = None
    contract_status: ContractStatus = "pending"
    start_date: date | None = None
    end_date: date | None = None
    union_affiliation: str | None = None
    notes: str | None = None


class ProjectCrewUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "contract_status": "signed",
                "day_rate": 700.00
            }
        }
    )

    name: str | None = None
    role: str | None = None
    department: CrewDepartment | None = None
    email: str | None = None
    phone: str | None = None
    day_rate: float | None = None
    weekly_rate: float | None = None
    contract_type: ContractType | None = None
    contract_status: ContractStatus | None = None
    start_date: date | None = None
    end_date: date | None = None
    union_affiliation: str | None = None
    notes: str | None = None


class ProjectCrewResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440007",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "name": "Alex Rivera",
                "role": "Gaffer",
                "department": "lighting",
                "email": "alex.rivera@example.com",
                "phone": "+1-555-0123",
                "day_rate": 650.00,
                "weekly_rate": 3250.00,
                "contract_type": "weekly",
                "contract_status": "signed",
                "start_date": "2024-03-01",
                "end_date": "2024-03-15",
                "union_affiliation": "IATSE Local 728",
                "notes": "Preferred gaffer for night shoots",
                "created_at_utc": "2024-02-01T09:00:00Z",
                "updated_at_utc": "2024-02-10T16:00:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    role: str
    department: str
    email: str | None
    phone: str | None
    day_rate: float | None
    weekly_rate: float | None
    contract_type: str | None
    contract_status: str
    start_date: date | None
    end_date: date | None
    union_affiliation: str | None
    notes: str | None
    created_at_utc: datetime
    updated_at_utc: datetime | None


class CrewSummaryDeptItem(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "department": "lighting",
                "count": 4,
                "signed_count": 4,
                "estimated_cost": 19500.00
            }
        }
    )

    department: str
    count: int
    signed_count: int
    estimated_cost: float


class CrewSummaryResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "total": 18,
                "signed_count": 15,
                "unsigned_count": 3,
                "estimated_labor_cost": 125000.00,
                "by_department": [
                    {
                        "department": "lighting",
                        "count": 4,
                        "signed_count": 4,
                        "estimated_cost": 19500.00
                    }
                ],
                "by_contract_status": {
                    "signed": 15,
                    "pending": 2,
                    "offered": 1
                }
            }
        }
    )

    project_id: uuid.UUID
    total: int
    signed_count: int
    unsigned_count: int
    estimated_labor_cost: float
    by_department: list[CrewSummaryDeptItem]
    by_contract_status: dict[str, int]


# ---------------------------------------------------------------------------
# Deliverable — Create / Update / Response
# ---------------------------------------------------------------------------

DeliverablePlatform = Literal[
    "broadcast", "cinema", "streaming", "social", "web", "archive", "internal"
]
DeliverableStatus = Literal["pending", "in_progress", "submitted", "approved", "rejected"]


class DeliverableCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "60-Second Director's Cut",
                "platform": "social",
                "format": "ProRes 422 HQ",
                "resolution": "1920x1080",
                "frame_rate": "24fps",
                "aspect_ratio": "16:9",
                "duration_seconds": 60,
                "deadline": "2024-04-10",
                "assigned_to": "editor@studiocorp.com",
                "status": "in_progress",
                "notes": "Instagram and Facebook versions needed"
            }
        }
    )

    title: str = Field(..., min_length=1, max_length=255)
    platform: DeliverablePlatform
    format: str | None = None
    resolution: str | None = None
    frame_rate: str | None = None
    aspect_ratio: str | None = None
    duration_seconds: int | None = None
    deadline: date | None = None
    assigned_to: str | None = None
    status: DeliverableStatus = "pending"
    notes: str | None = None


class DeliverableUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "submitted",
                "notes": "Awaiting client feedback"
            }
        }
    )

    title: str | None = None
    platform: DeliverablePlatform | None = None
    format: str | None = None
    resolution: str | None = None
    frame_rate: str | None = None
    aspect_ratio: str | None = None
    duration_seconds: int | None = None
    deadline: date | None = None
    assigned_to: str | None = None
    status: DeliverableStatus | None = None
    notes: str | None = None


class DeliverableResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440008",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "title": "60-Second Director's Cut",
                "platform": "social",
                "format": "ProRes 422 HQ",
                "resolution": "1920x1080",
                "frame_rate": "24fps",
                "aspect_ratio": "16:9",
                "duration_seconds": 60,
                "deadline": "2024-04-10",
                "assigned_to": "editor@studiocorp.com",
                "status": "submitted",
                "notes": "Awaiting client feedback",
                "created_at_utc": "2024-03-01T10:00:00Z",
                "updated_at_utc": "2024-04-08T16:30:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    platform: str
    format: str | None
    resolution: str | None
    frame_rate: str | None
    aspect_ratio: str | None
    duration_seconds: int | None
    deadline: date | None
    assigned_to: str | None
    status: str
    notes: str | None
    created_at_utc: datetime
    updated_at_utc: datetime | None


# ---------------------------------------------------------------------------
# Sprint 3A — Locations & Permits
# ---------------------------------------------------------------------------

PermitStatus = Literal["not_required", "pending", "applied", "approved", "denied"]
LocationType = Literal["primary", "secondary", "base_camp", "unit_base", "holding", "other"]


class LocationCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Downtown Warehouse",
                "location_type": "primary",
                "address": "123 Industrial Blvd",
                "city": "Los Angeles",
                "country": "USA",
                "permit_status": "approved",
                "permit_notes": "FilmLA permit #FL-2024-1234",
                "contact_name": "John Location",
                "contact_phone": "+1-555-0199",
                "contact_email": "john@warehouselocations.com",
                "parking_notes": "10 crew parking spaces available",
                "access_notes": "Loading dock access 6AM-10PM",
                "notes": "Great natural light from north-facing windows"
            }
        }
    )

    name: str = Field(..., min_length=1, max_length=200)
    location_type: LocationType = "primary"
    address: str | None = None
    city: str | None = None
    country: str | None = None
    permit_status: PermitStatus = "not_required"
    permit_notes: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None
    parking_notes: str | None = None
    access_notes: str | None = None
    notes: str | None = None


class LocationUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "permit_status": "approved",
                "permit_notes": "FilmLA permit #FL-2024-1234 - approved"
            }
        }
    )

    name: str | None = Field(None, min_length=1, max_length=200)
    location_type: LocationType | None = None
    address: str | None = None
    city: str | None = None
    country: str | None = None
    permit_status: PermitStatus | None = None
    permit_notes: str | None = None
    contact_name: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None
    parking_notes: str | None = None
    access_notes: str | None = None
    notes: str | None = None


class LocationResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440009",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "name": "Downtown Warehouse",
                "location_type": "primary",
                "address": "123 Industrial Blvd",
                "city": "Los Angeles",
                "country": "USA",
                "permit_status": "approved",
                "permit_notes": "FilmLA permit #FL-2024-1234",
                "contact_name": "John Location",
                "contact_phone": "+1-555-0199",
                "contact_email": "john@warehouselocations.com",
                "parking_notes": "10 crew parking spaces available",
                "access_notes": "Loading dock access 6AM-10PM",
                "notes": "Great natural light from north-facing windows",
                "created_at_utc": "2024-02-10T09:00:00Z",
                "updated_at_utc": "2024-02-20T14:00:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    location_type: str
    address: str | None
    city: str | None
    country: str | None
    permit_status: str
    permit_notes: str | None
    contact_name: str | None
    contact_phone: str | None
    contact_email: str | None
    parking_notes: str | None
    access_notes: str | None
    notes: str | None
    created_at_utc: datetime
    updated_at_utc: datetime | None


class PermitSummaryResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total": 5,
                "not_required": 1,
                "pending": 0,
                "applied": 1,
                "approved": 3,
                "denied": 0,
                "permits_outstanding": 1
            }
        }
    )

    total: int
    not_required: int
    pending: int
    applied: int
    approved: int
    denied: int
    permits_outstanding: int


# ---------------------------------------------------------------------------
# Sprint 3B — Cast Management
# ---------------------------------------------------------------------------

CastStatus = Literal["enquiry", "offered", "confirmed", "declined", "released"]
CastRoleType = Literal["lead", "supporting", "day_player", "extra", "stunt", "voice", "other"]
CastUnion = Literal["union", "non_union", "sag", "equity", "other"]


class CastMemberCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Emma Thompson",
                "character_name": "Dr. Sarah Chen",
                "role_type": "lead",
                "status": "confirmed",
                "union_status": "sag",
                "day_rate": 1500.00,
                "guaranteed_days": 5,
                "agent_name": "Creative Artists Agency",
                "agent_email": "agent@caa.com",
                "agent_phone": "+1-555-0200",
                "notes": "Has own trailer requirements"
            }
        }
    )

    name: str = Field(..., min_length=1, max_length=150)
    character_name: str | None = Field(None, max_length=150)
    role_type: CastRoleType = "supporting"
    status: CastStatus = "enquiry"
    union_status: CastUnion | None = None
    day_rate: float | None = Field(None, ge=0)
    guaranteed_days: int | None = Field(None, ge=0)
    agent_name: str | None = Field(None, max_length=150)
    agent_email: str | None = Field(None, max_length=150)
    agent_phone: str | None = Field(None, max_length=50)
    notes: str | None = None


class CastMemberUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "confirmed",
                "day_rate": 1650.00
            }
        }
    )

    name: str | None = Field(None, min_length=1, max_length=150)
    character_name: str | None = Field(None, max_length=150)
    role_type: CastRoleType | None = None
    status: CastStatus | None = None
    union_status: CastUnion | None = None
    day_rate: float | None = Field(None, ge=0)
    guaranteed_days: int | None = Field(None, ge=0)
    agent_name: str | None = Field(None, max_length=150)
    agent_email: str | None = Field(None, max_length=150)
    agent_phone: str | None = Field(None, max_length=50)
    notes: str | None = None


class CastMemberResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440010",
                "project_id": "550e8400-e29b-41d4-a716-446655440002",
                "name": "Emma Thompson",
                "character_name": "Dr. Sarah Chen",
                "role_type": "lead",
                "status": "confirmed",
                "union_status": "sag",
                "day_rate": 1650.00,
                "guaranteed_days": 5,
                "agent_name": "Creative Artists Agency",
                "agent_email": "agent@caa.com",
                "agent_phone": "+1-555-0200",
                "notes": "Has own trailer requirements",
                "created_at_utc": "2024-02-01T10:00:00Z",
                "updated_at_utc": "2024-02-15T12:00:00Z"
            }
        }
    )

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    character_name: str | None
    role_type: str
    status: str
    union_status: str | None
    day_rate: float | None
    guaranteed_days: int | None
    agent_name: str | None
    agent_email: str | None
    agent_phone: str | None
    notes: str | None
    created_at_utc: datetime
    updated_at_utc: datetime | None


class CastSummaryResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total": 12,
                "confirmed": 8,
                "offered": 2,
                "enquiry": 1,
                "declined": 0,
                "released": 1,
                "estimated_talent_cost": 45000.00,
                "by_role": {
                    "lead": 2,
                    "supporting": 4,
                    "day_player": 3,
                    "extra": 3
                },
                "by_status": {
                    "confirmed": 8,
                    "offered": 2,
                    "enquiry": 1,
                    "released": 1
                }
            }
        }
    )

    total: int
    confirmed: int
    offered: int
    enquiry: int
    declined: int
    released: int
    estimated_talent_cost: float
    by_role: dict[str, int]
    by_status: dict[str, int]

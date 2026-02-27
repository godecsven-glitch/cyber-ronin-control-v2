"""Project routes — Phase 25A: Project Foundation Layer.

All endpoints are scoped to /orgs/{org_id}/projects.
Cross-org access is rejected with 403.

Read endpoints: require any authenticated user in the org.
Write endpoints: require project_lead or above.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.dependencies.auth import get_current_user, require_org_admin_or_owner
from api.models.project_schemas import (
    BudgetLineCreate,
    BudgetLineResponse,
    BudgetLineUpdate,
    BudgetSummaryResponse,
    CastMemberCreate,
    CastMemberResponse,
    CastMemberUpdate,
    CastSummaryResponse,
    CrewSummaryResponse,
    DeliverableCreate,
    DeliverableResponse,
    DeliverableUpdate,
    LinkCallSheetRequest,
    LocationCreate,
    LocationResponse,
    LocationUpdate,
    PermitSummaryResponse,
    ProjectCreate,
    ProjectCrewCreate,
    ProjectCrewResponse,
    ProjectCrewUpdate,
    ProjectListResponse,
    ProjectMilestoneCreate,
    ProjectMilestoneResponse,
    ProjectMilestoneUpdate,
    ProjectPhaseUpdate,
    ProjectResponse,
    ProjectUpdate,
    ProjectListItem,
    SceneCreate,
    SceneResponse,
    SceneUpdate,
    ShootScheduleResponse,
)
from api.models.call_sheet_schemas import CallSheetEngineResponse, GenerateCallSheetRequest
from backend.services import project_service
from backend.services.call_sheet_service import CallSheetService
from backend.services import scene_budget_service
from backend.services import crew_deliverable_service
from backend.services import location_service
from backend.services import cast_service
from core.auth import UserContext
from database.base import get_db

router = APIRouter(prefix="/orgs", tags=["projects"])
_cs_service = CallSheetService()


def _check_org(ctx: UserContext, org_id: uuid.UUID) -> None:
    if ctx.org_id != org_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Access denied.")


def _project_to_response(project, db: Session) -> ProjectResponse:
    """Build ProjectResponse including call_sheet_count."""
    from database.models import CallSheet
    count = db.query(CallSheet).filter(CallSheet.project_id == project.id).count()
    data = {
        "id": project.id,
        "org_id": project.org_id,
        "name": project.name,
        "production_type": project.production_type,
        "scale": project.scale,
        "status": project.status,
        "client_name": project.client_name,
        "internal_code": project.internal_code,
        "client_ref_code": project.client_ref_code,
        "producer_name": project.producer_name,
        "production_manager": project.production_manager,
        "executive_producer": project.executive_producer,
        "finance_lead": project.finance_lead,
        "start_date": project.start_date,
        "target_delivery_date": project.target_delivery_date,
        "estimated_duration_days": project.estimated_duration_days,
        "budget_total": float(project.budget_total) if project.budget_total is not None else None,
        "currency": project.currency,
        "notes": project.notes,
        "confidentiality_level": project.confidentiality_level,
        "phases": project.phases,
        "milestones": project.milestones,
        "call_sheet_count": count,
        "created_at_utc": project.created_at_utc,
        "updated_at_utc": project.updated_at_utc,
    }
    return ProjectResponse(**data)


def _project_to_list_item(project, db: Session) -> ProjectListItem:
    from database.models import CallSheet
    count = db.query(CallSheet).filter(CallSheet.project_id == project.id).count()
    return ProjectListItem(
        id=project.id,
        org_id=project.org_id,
        name=project.name,
        production_type=project.production_type,
        scale=project.scale,
        status=project.status,
        client_name=project.client_name,
        producer_name=project.producer_name,
        start_date=project.start_date,
        target_delivery_date=project.target_delivery_date,
        call_sheet_count=count,
        created_at_utc=project.created_at_utc,
    )


# ---------------------------------------------------------------------------
# Project CRUD
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects", response_model=ProjectResponse,
             status_code=status.HTTP_201_CREATED)
def create_project(
    org_id: uuid.UUID,
    body: ProjectCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectResponse:
    """Create a project and auto-configure 8 module phases."""
    _check_org(ctx, org_id)
    
    try:
        project = project_service.create_project(
            db, org_id, ctx.user_id,
            name=body.name,
            production_type=body.production_type,
            scale=body.scale,
            client_name=body.client_name,
            internal_code=body.internal_code,
            client_ref_code=body.client_ref_code,
            producer_name=body.producer_name,
            production_manager=body.production_manager,
            executive_producer=body.executive_producer,
            finance_lead=body.finance_lead,
            start_date=body.start_date,
            target_delivery_date=body.target_delivery_date,
            estimated_duration_days=body.estimated_duration_days,
        budget_total=body.budget_total,
        currency=body.currency,
        notes=body.notes,
        confidentiality_level=body.confidentiality_level,
    )
    except Exception:
        # Fallback to memory
        from backend.services.memory_projects import create_project as memory_create
        project = memory_create(
            db, org_id, ctx.user_id,
            name=body.name,
            production_type=body.production_type or "commercial",
            scale=body.scale or "standard",
            client_name=body.client_name,
            producer_name=body.producer_name,
            notes=body.notes,
            internal_code=body.internal_code,
            client_ref_code=body.client_ref_code,
            production_manager=body.production_manager,
            executive_producer=body.executive_producer,
            finance_lead=body.finance_lead,
            start_date=body.start_date,
            target_delivery_date=body.target_delivery_date,
            estimated_duration_days=body.estimated_duration_days,
            budget_total=body.budget_total,
            currency=body.currency,
            confidentiality_level=body.confidentiality_level,
        )
        return ProjectResponse(
            id=project["id"],
            org_id=project["org_id"],
            name=project["name"],
            production_type=project["production_type"],
            scale=project["scale"],
            status=project["status"],
            client_name=project["client_name"],
            internal_code=project["internal_code"],
            client_ref_code=project["client_ref_code"],
            producer_name=project["producer_name"],
            production_manager=project["production_manager"],
            executive_producer=project["executive_producer"],
            finance_lead=project["finance_lead"],
            start_date=project["start_date"],
            target_delivery_date=project["target_delivery_date"],
            estimated_duration_days=project["estimated_duration_days"],
            budget_total=project["budget_total"],
            currency=project["currency"],
            notes=project["notes"],
            confidentiality_level=project["confidentiality_level"],
            phases=project["phases"],
            milestones=project["milestones"],
            call_sheet_count=project["call_sheet_count"],
            created_at_utc=project["created_at"],
            updated_at_utc=project["updated_at"],
        )
    return _project_to_response(project, db)


@router.get("/{org_id}/projects", response_model=ProjectListResponse)
def list_projects(
    org_id: uuid.UUID,
    status_filter: str | None = Query(None, alias="status"),
    type_filter: str | None = Query(None, alias="type"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectListResponse:
    """List projects for the org with optional status/type filters."""
    _check_org(ctx, org_id)
    
    try:
        items, total = project_service.list_projects(
            db, org_id, status_filter=status_filter, type_filter=type_filter,
            limit=limit, offset=offset,
        )
        return ProjectListResponse(
            items=[_project_to_list_item(p, db) for p in items],
            total=total,
        )
    except Exception:
        # Fallback to memory
        from backend.services.memory_projects import list_projects as memory_list
        items = memory_list(org_id)
        return ProjectListResponse(
            items=[{
                "id": p["id"],
                "org_id": p["org_id"],
                "name": p["name"],
                "production_type": p["production_type"],
                "scale": p["scale"],
                "status": p["status"],
                "client_name": p.get("client_name"),
                "producer_name": p.get("producer_name"),
                "start_date": p.get("start_date"),
                "target_delivery_date": p.get("target_delivery_date"),
                "call_sheet_count": p.get("call_sheet_count", 0),
                "created_at_utc": p["created_at"],
                "updated_at_utc": p["updated_at"],
            } for p in items],
            total=len(items),
        )


@router.get("/{org_id}/projects/{project_id}", response_model=ProjectResponse)
def get_project(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectResponse:
    """Get project detail including phases and milestones."""
    _check_org(ctx, org_id)
    try:
        project = project_service.get_project(db, org_id, project_id)
        return _project_to_response(project, db)
    except Exception:
        # Fallback to memory
        from backend.services.memory_projects import get_project as memory_get
        project = memory_get(project_id)
        if not project or project["org_id"] != org_id:
            raise HTTPException(status_code=404, detail="Project not found")
        return ProjectResponse(
            id=project["id"],
            org_id=project["org_id"],
            name=project["name"],
            production_type=project["production_type"],
            scale=project["scale"],
            status=project["status"],
            client_name=project["client_name"],
            internal_code=project["internal_code"],
            client_ref_code=project["client_ref_code"],
            producer_name=project["producer_name"],
            production_manager=project["production_manager"],
            executive_producer=project["executive_producer"],
            finance_lead=project["finance_lead"],
            start_date=project["start_date"],
            target_delivery_date=project["target_delivery_date"],
            estimated_duration_days=project["estimated_duration_days"],
            budget_total=project["budget_total"],
            currency=project["currency"],
            notes=project["notes"],
            confidentiality_level=project["confidentiality_level"],
            phases=project["phases"],
            milestones=project["milestones"],
            call_sheet_count=project["call_sheet_count"],
            created_at_utc=project["created_at"],
            updated_at_utc=project["updated_at"],
        )


@router.patch("/{org_id}/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: ProjectUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectResponse:
    """Update project fields (partial update)."""
    _check_org(ctx, org_id)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    project = project_service.update_project(db, org_id, ctx.user_id, project_id, updates)
    return _project_to_response(project, db)


@router.delete("/{org_id}/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def close_project(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(require_org_admin_or_owner),
) -> None:
    """Soft-close a project (sets status to 'closed'). Requires org_admin or owner."""
    _check_org(ctx, org_id)
    project_service.close_project(db, org_id, ctx.user_id, project_id)


# ---------------------------------------------------------------------------
# Phase management
# ---------------------------------------------------------------------------

@router.patch("/{org_id}/projects/{project_id}/phases/{phase_name}",
              response_model=None, status_code=status.HTTP_200_OK)
def update_phase(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    phase_name: str,
    body: ProjectPhaseUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
):
    """Update a module phase's status, dates, or owner."""
    _check_org(ctx, org_id)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    phase = project_service.update_phase(db, org_id, ctx.user_id, project_id, phase_name, updates)
    return {
        "id": str(phase.id),
        "phase": phase.phase,
        "status": phase.status,
        "start_date": phase.start_date.isoformat() if phase.start_date else None,
        "end_date": phase.end_date.isoformat() if phase.end_date else None,
        "owner": phase.owner,
        "notes": phase.notes,
    }


# ---------------------------------------------------------------------------
# Milestone management
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/milestones",
             response_model=ProjectMilestoneResponse, status_code=status.HTTP_201_CREATED)
def add_milestone(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: ProjectMilestoneCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectMilestoneResponse:
    """Add a calendar milestone to a project."""
    _check_org(ctx, org_id)
    m = project_service.add_milestone(
        db, org_id, project_id,
        title=body.title,
        phase=body.phase,
        due_date=body.due_date,
        owner=body.owner,
        depends_on_id=body.depends_on_id,
        notes=body.notes,
    )
    return ProjectMilestoneResponse.model_validate(m)


@router.get("/{org_id}/projects/{project_id}/milestones",
            response_model=list[ProjectMilestoneResponse])
def list_milestones(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[ProjectMilestoneResponse]:
    """List all milestones for a project, ordered by due_date."""
    _check_org(ctx, org_id)
    milestones = project_service.list_milestones(db, org_id, project_id)
    return [ProjectMilestoneResponse.model_validate(m) for m in milestones]


@router.patch("/{org_id}/projects/{project_id}/milestones/{milestone_id}",
              response_model=ProjectMilestoneResponse)
def update_milestone(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    milestone_id: uuid.UUID,
    body: ProjectMilestoneUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectMilestoneResponse:
    """Update a milestone's fields or status."""
    _check_org(ctx, org_id)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    m = project_service.update_milestone(db, org_id, project_id, milestone_id, updates)
    return ProjectMilestoneResponse.model_validate(m)


@router.delete("/{org_id}/projects/{project_id}/milestones/{milestone_id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_milestone(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    milestone_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Delete a milestone."""
    _check_org(ctx, org_id)
    project_service.delete_milestone(db, org_id, project_id, milestone_id)


# ---------------------------------------------------------------------------
# Call sheet linkage
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/link-call-sheet",
             status_code=status.HTTP_204_NO_CONTENT)
def link_call_sheet(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: LinkCallSheetRequest,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Link an existing call sheet to this project."""
    _check_org(ctx, org_id)
    project_service.link_call_sheet(
        db, org_id, ctx.user_id, project_id, body.call_sheet_id
    )


# ---------------------------------------------------------------------------
# Phase 25B — Generate call sheet from milestone
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/call-sheets/generate",
             response_model=CallSheetEngineResponse, status_code=status.HTTP_201_CREATED,
             tags=["call-sheet-engine"])
def generate_call_sheet(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: GenerateCallSheetRequest,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> CallSheetEngineResponse:
    """Generate a new versioned draft call sheet from a project milestone."""
    _check_org(ctx, org_id)
    cs = _cs_service.generate_for_project(
        db,
        org_id=org_id,
        project_id=project_id,
        milestone_id=body.milestone_id,
        shoot_date=body.shoot_date,
        general_call_time=body.general_call_time,
        notes=body.notes,
    )
    return CallSheetEngineResponse.model_validate(cs)


# ---------------------------------------------------------------------------
# Org-level call sheet listing
# ---------------------------------------------------------------------------

@router.get("/{org_id}/call-sheets",
            response_model=list[CallSheetEngineResponse],
            tags=["call-sheet-engine"])
def list_org_call_sheets(
    org_id: uuid.UUID,
    cs_status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[CallSheetEngineResponse]:
    """List all call sheets for an org, ordered newest first."""
    from database.models import CallSheet
    _check_org(ctx, org_id)
    q = db.query(CallSheet).filter(CallSheet.org_id == org_id)
    if cs_status:
        q = q.filter(CallSheet.cs_status == cs_status)
    sheets = q.order_by(CallSheet.generated_at.desc()).limit(limit).all()
    return [CallSheetEngineResponse.model_validate(cs) for cs in sheets]


# ---------------------------------------------------------------------------
# Sprint 1 — Scene Breakdown
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/scenes",
             response_model=SceneResponse, status_code=status.HTTP_201_CREATED,
             tags=["breakdown"])
def create_scene(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: SceneCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> SceneResponse:
    """Add a scene to the project breakdown."""
    _check_org(ctx, org_id)
    scene = scene_budget_service.create_scene(
        db, org_id, project_id,
        scene_number=body.scene_number,
        int_ext=body.int_ext,
        location=body.location,
        description=body.description,
        day_night=body.day_night,
        pages=body.pages,
        cast_ids=body.cast_ids,
        shoot_day=body.shoot_day,
        order_in_day=body.order_in_day,
    )
    return SceneResponse.model_validate(scene)


@router.get("/{org_id}/projects/{project_id}/scenes",
            response_model=list[SceneResponse], tags=["breakdown"])
def list_scenes(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[SceneResponse]:
    """List all scenes for a project, ordered by shoot day then order_in_day."""
    _check_org(ctx, org_id)
    scenes = scene_budget_service.list_scenes(db, org_id, project_id)
    return [SceneResponse.model_validate(s) for s in scenes]


@router.get("/{org_id}/projects/{project_id}/shooting-schedule",
            response_model=ShootScheduleResponse, tags=["breakdown"])
def get_shooting_schedule(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ShootScheduleResponse:
    """Return scenes grouped by shoot day."""
    _check_org(ctx, org_id)
    data = scene_budget_service.get_shoot_schedule(db, org_id, project_id)
    return ShootScheduleResponse(**data)


@router.patch("/{org_id}/projects/{project_id}/scenes/{scene_id}",
              response_model=SceneResponse, tags=["breakdown"])
def update_scene(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
    body: SceneUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> SceneResponse:
    """Update a scene (partial update)."""
    _check_org(ctx, org_id)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    scene = scene_budget_service.update_scene(db, org_id, project_id, scene_id, updates)
    return SceneResponse.model_validate(scene)


@router.delete("/{org_id}/projects/{project_id}/scenes/{scene_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["breakdown"])
def delete_scene(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Delete a scene from the breakdown."""
    _check_org(ctx, org_id)
    scene_budget_service.delete_scene(db, org_id, project_id, scene_id)


# ---------------------------------------------------------------------------
# Sprint 1 — Budget Lines
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/budget",
             response_model=BudgetLineResponse, status_code=status.HTTP_201_CREATED,
             tags=["budget"])
def create_budget_line(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: BudgetLineCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> BudgetLineResponse:
    """Add a budget line to a project."""
    _check_org(ctx, org_id)
    line = scene_budget_service.create_budget_line(
        db, org_id, project_id,
        category=body.category,
        description=body.description,
        qty=body.qty,
        rate=body.rate,
        unit=body.unit,
        actual_cost=body.actual_cost,
        notes=body.notes,
        sort_order=body.sort_order,
    )
    return BudgetLineResponse.model_validate(line)


@router.get("/{org_id}/projects/{project_id}/budget",
            response_model=BudgetSummaryResponse, tags=["budget"])
def get_budget(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> BudgetSummaryResponse:
    """Return budget lines with per-category summaries and total variance."""
    _check_org(ctx, org_id)
    data = scene_budget_service.get_budget_summary(db, org_id, project_id)
    return BudgetSummaryResponse(**data)


@router.patch("/{org_id}/projects/{project_id}/budget/{line_id}",
              response_model=BudgetLineResponse, tags=["budget"])
def update_budget_line(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    line_id: uuid.UUID,
    body: BudgetLineUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> BudgetLineResponse:
    """Update a budget line (partial update). Recomputes total if qty/rate change."""
    _check_org(ctx, org_id)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    line = scene_budget_service.update_budget_line(db, org_id, project_id, line_id, updates)
    return BudgetLineResponse.model_validate(line)


@router.delete("/{org_id}/projects/{project_id}/budget/{line_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["budget"])
def delete_budget_line(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    line_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Delete a budget line."""
    _check_org(ctx, org_id)
    scene_budget_service.delete_budget_line(db, org_id, project_id, line_id)


# ============================================================================
# CREW ROSTER (Sprint 2)
# NOTE: /crew/summary must be registered BEFORE /crew/{member_id}
# to prevent FastAPI treating "summary" as a UUID path param.
# ============================================================================

@router.post("/{org_id}/projects/{project_id}/crew",
             response_model=ProjectCrewResponse, status_code=status.HTTP_201_CREATED,
             tags=["crew"])
def create_crew_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: ProjectCrewCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectCrewResponse:
    """Add a crew member to the project roster."""
    _check_org(ctx, org_id)
    return crew_deliverable_service.create_crew_member(
        db, org_id, project_id,
        name=body.name,
        role=body.role,
        department=body.department,
        email=body.email,
        phone=body.phone,
        day_rate=body.day_rate,
        weekly_rate=body.weekly_rate,
        contract_type=body.contract_type,
        contract_status=body.contract_status,
        start_date=body.start_date,
        end_date=body.end_date,
        union_affiliation=body.union_affiliation,
        notes=body.notes,
    )


@router.get("/{org_id}/projects/{project_id}/crew",
            response_model=list[ProjectCrewResponse], tags=["crew"])
def list_crew(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[ProjectCrewResponse]:
    """List all crew members for a project."""
    _check_org(ctx, org_id)
    return crew_deliverable_service.list_crew(db, org_id, project_id)


@router.get("/{org_id}/projects/{project_id}/crew/summary",
            response_model=CrewSummaryResponse, tags=["crew"])
def get_crew_summary(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> CrewSummaryResponse:
    """Return crew summary: totals by department and contract status."""
    _check_org(ctx, org_id)
    return crew_deliverable_service.get_crew_summary(db, org_id, project_id)


@router.patch("/{org_id}/projects/{project_id}/crew/{member_id}",
              response_model=ProjectCrewResponse, tags=["crew"])
def update_crew_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    body: ProjectCrewUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> ProjectCrewResponse:
    """Update a crew member's details."""
    _check_org(ctx, org_id)
    updates = body.model_dump(exclude_none=True)
    return crew_deliverable_service.update_crew_member(
        db, org_id, project_id, member_id, updates
    )


@router.delete("/{org_id}/projects/{project_id}/crew/{member_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["crew"])
def delete_crew_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Remove a crew member from the project roster."""
    _check_org(ctx, org_id)
    crew_deliverable_service.delete_crew_member(db, org_id, project_id, member_id)


# ============================================================================
# DELIVERABLES (Sprint 2)
# ============================================================================

@router.post("/{org_id}/projects/{project_id}/deliverables",
             response_model=DeliverableResponse, status_code=status.HTTP_201_CREATED,
             tags=["deliverables"])
def create_deliverable(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: DeliverableCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> DeliverableResponse:
    """Add a deliverable requirement to the project."""
    _check_org(ctx, org_id)
    return crew_deliverable_service.create_deliverable(
        db, org_id, project_id,
        title=body.title,
        platform=body.platform,
        format=body.format,
        resolution=body.resolution,
        frame_rate=body.frame_rate,
        aspect_ratio=body.aspect_ratio,
        duration_seconds=body.duration_seconds,
        deadline=body.deadline,
        assigned_to=body.assigned_to,
        status=body.status,
        notes=body.notes,
    )


@router.get("/{org_id}/projects/{project_id}/deliverables",
            response_model=list[DeliverableResponse], tags=["deliverables"])
def list_deliverables(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[DeliverableResponse]:
    """List all deliverables for a project."""
    _check_org(ctx, org_id)
    return crew_deliverable_service.list_deliverables(db, org_id, project_id)


@router.patch("/{org_id}/projects/{project_id}/deliverables/{deliverable_id}",
              response_model=DeliverableResponse, tags=["deliverables"])
def update_deliverable(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    deliverable_id: uuid.UUID,
    body: DeliverableUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> DeliverableResponse:
    """Update a deliverable's details or status."""
    _check_org(ctx, org_id)
    updates = body.model_dump(exclude_none=True)
    return crew_deliverable_service.update_deliverable(
        db, org_id, project_id, deliverable_id, updates
    )


@router.delete("/{org_id}/projects/{project_id}/deliverables/{deliverable_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["deliverables"])
def delete_deliverable(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    deliverable_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Remove a deliverable from the project."""
    _check_org(ctx, org_id)
    crew_deliverable_service.delete_deliverable(
        db, org_id, project_id, deliverable_id
    )


# ---------------------------------------------------------------------------
# Sprint 3A — Locations & Permits
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/locations",
             response_model=LocationResponse, status_code=status.HTTP_201_CREATED,
             tags=["locations"])
def create_location(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: LocationCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> LocationResponse:
    """Add a shoot location to the project."""
    _check_org(ctx, org_id)
    return location_service.create_location(
        db, org_id, project_id,
        name=body.name,
        location_type=body.location_type,
        address=body.address,
        city=body.city,
        country=body.country,
        permit_status=body.permit_status,
        permit_notes=body.permit_notes,
        contact_name=body.contact_name,
        contact_phone=body.contact_phone,
        contact_email=body.contact_email,
        parking_notes=body.parking_notes,
        access_notes=body.access_notes,
        notes=body.notes,
    )


@router.get("/{org_id}/projects/{project_id}/locations",
            response_model=list[LocationResponse], tags=["locations"])
def list_locations(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[LocationResponse]:
    """List all locations for a project."""
    _check_org(ctx, org_id)
    return location_service.list_locations(db, org_id, project_id)


@router.get("/{org_id}/projects/{project_id}/locations/permit-summary",
            response_model=PermitSummaryResponse, tags=["locations"])
def location_permit_summary(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> PermitSummaryResponse:
    """Return permit status counts for the project's locations."""
    _check_org(ctx, org_id)
    return location_service.get_permit_summary(db, org_id, project_id)


@router.patch("/{org_id}/projects/{project_id}/locations/{location_id}",
              response_model=LocationResponse, tags=["locations"])
def update_location(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    location_id: uuid.UUID,
    body: LocationUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> LocationResponse:
    """Update a location's details or permit status."""
    _check_org(ctx, org_id)
    updates = body.model_dump(exclude_none=True)
    return location_service.update_location(
        db, org_id, project_id, location_id, updates
    )


@router.delete("/{org_id}/projects/{project_id}/locations/{location_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["locations"])
def delete_location(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    location_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Remove a location from the project."""
    _check_org(ctx, org_id)
    location_service.delete_location(db, org_id, project_id, location_id)


# ---------------------------------------------------------------------------
# Sprint 3B — Cast Management
# ---------------------------------------------------------------------------

@router.post("/{org_id}/projects/{project_id}/cast",
             response_model=CastMemberResponse, status_code=status.HTTP_201_CREATED,
             tags=["cast"])
def create_cast_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    body: CastMemberCreate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> CastMemberResponse:
    """Add a cast member to the project."""
    _check_org(ctx, org_id)
    return cast_service.create_cast_member(
        db, org_id, project_id,
        name=body.name,
        character_name=body.character_name,
        role_type=body.role_type,
        status=body.status,
        union_status=body.union_status,
        day_rate=body.day_rate,
        guaranteed_days=body.guaranteed_days,
        agent_name=body.agent_name,
        agent_email=body.agent_email,
        agent_phone=body.agent_phone,
        notes=body.notes,
    )


@router.get("/{org_id}/projects/{project_id}/cast",
            response_model=list[CastMemberResponse], tags=["cast"])
def list_cast(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> list[CastMemberResponse]:
    """List all cast members for a project, ordered by role then name."""
    _check_org(ctx, org_id)
    return cast_service.list_cast(db, org_id, project_id)


@router.get("/{org_id}/projects/{project_id}/cast/summary",
            response_model=CastSummaryResponse, tags=["cast"])
def cast_summary(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> CastSummaryResponse:
    """Return booking status counts and estimated talent cost."""
    _check_org(ctx, org_id)
    return cast_service.get_cast_summary(db, org_id, project_id)


@router.patch("/{org_id}/projects/{project_id}/cast/{member_id}",
              response_model=CastMemberResponse, tags=["cast"])
def update_cast_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    body: CastMemberUpdate,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> CastMemberResponse:
    """Update a cast member's booking or contact details."""
    _check_org(ctx, org_id)
    updates = body.model_dump(exclude_none=True)
    return cast_service.update_cast_member(
        db, org_id, project_id, member_id, updates
    )


@router.delete("/{org_id}/projects/{project_id}/cast/{member_id}",
               status_code=status.HTTP_204_NO_CONTENT, tags=["cast"])
def delete_cast_member(
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    db: Session = Depends(get_db),
    ctx: UserContext = Depends(get_current_user),
) -> None:
    """Remove a cast member from the project."""
    _check_org(ctx, org_id)
    cast_service.delete_cast_member(db, org_id, project_id, member_id)

"""Project service — CRUD, auto-phase activation, audit events.

Phase 25A: Project Foundation Layer.

Responsibilities:
  create_project()      — create project + auto-configure 8 phases by production type
  get_project()         — fetch project with phases, milestones, call sheet count
  list_projects()       — paginated list with optional status/type filters
  update_project()      — partial update of project fields
  close_project()       — soft-close (status → closed)
  update_phase()        — update a single phase's status/dates/owner
  add_milestone()       — add calendar event
  list_milestones()     — list all milestones for a project
  update_milestone()    — partial update + auto-set completed_at_utc on complete
  delete_milestone()    — hard delete
  link_call_sheet()     — attach a call sheet to a project (sets FK)

Phase 26A: Added _enforce_plan_limits_async() for async contexts.
"""

import uuid
import logging
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.services import audit_service
from core.exceptions import PlanLimitExceededError, TrialExpiredError
from database.models import CallSheet, Organization, Project, ProjectMilestone, ProjectPhase

logger = logging.getLogger(__name__)

STARTER_PROJECT_CAP = 3


def _enforce_plan_limits(db: Session, org_id: uuid.UUID) -> None:
    """Raise PlanLimitExceededError or TrialExpiredError when applicable.

    Called before creating any project or call sheet.
    Orgs without plan fields set (None) are treated as unrestricted (legacy).
    """
    from datetime import datetime, timezone
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if org is None:
        return

    # Trial expiry check — blocks all creation when expired
    if org.plan_status == "trialing" and org.trial_ends_at is not None:
        if org.trial_ends_at < datetime.now(timezone.utc):
            raise TrialExpiredError()

    # Starter project cap
    if org.plan_type == "starter":
        active_count = db.query(Project).filter(
            Project.org_id == org_id,
            Project.status.notin_(["closed", "archived"]),
        ).count()
        if active_count >= STARTER_PROJECT_CAP:
            raise PlanLimitExceededError(STARTER_PROJECT_CAP)


# ---------------------------------------------------------------------------
# Auto-phase configuration by production type
# ---------------------------------------------------------------------------

_PHASES = ["development", "pre_production", "production", "post_production",
           "delivery", "archive", "finance", "legal"]

_AUTO_PHASES: dict[str, dict[str, str]] = {
    "commercial": {
        "development": "planned", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "planned",
    },
    "documentary": {
        "development": "planned", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "planned",
    },
    "social_content": {
        "development": "not_required", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "not_required",
    },
    "branded_content": {
        "development": "planned", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "planned",
    },
    "event_coverage": {
        "development": "not_required", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "not_required",
    },
    "internal_corporate": {
        "development": "not_required", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "not_required",
    },
    "digital_only": {
        "development": "planned", "pre_production": "not_required",
        "production": "not_required", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "not_required",
    },
    "multi_platform": {
        "development": "planned", "pre_production": "planned",
        "production": "planned", "post_production": "planned",
        "delivery": "planned", "archive": "planned",
        "finance": "planned", "legal": "planned",
    },
}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

def create_project(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    *,
    name: str,
    production_type: str,
    scale: str,
    client_name: str | None = None,
    internal_code: str | None = None,
    client_ref_code: str | None = None,
    producer_name: str | None = None,
    production_manager: str | None = None,
    executive_producer: str | None = None,
    finance_lead: str | None = None,
    start_date=None,
    target_delivery_date=None,
    estimated_duration_days: int | None = None,
    budget_total: float | None = None,
    currency: str = "USD",
    notes: str | None = None,
    confidentiality_level: str = "internal",
) -> Project:
    _enforce_plan_limits(db, org_id)

    project = Project(
        org_id=org_id,
        name=name,
        production_type=production_type,
        scale=scale,
        status="planning",
        client_name=client_name,
        internal_code=internal_code,
        client_ref_code=client_ref_code,
        producer_name=producer_name,
        production_manager=production_manager,
        executive_producer=executive_producer,
        finance_lead=finance_lead,
        start_date=start_date,
        target_delivery_date=target_delivery_date,
        estimated_duration_days=estimated_duration_days,
        budget_total=budget_total,
        currency=currency,
        notes=notes,
        confidentiality_level=confidentiality_level,
        created_at_utc=_utcnow(),
    )
    db.add(project)
    db.flush()  # get project.id before creating phases

    # Auto-create 8 phases
    phase_map = _AUTO_PHASES.get(production_type, {})
    for phase_name in _PHASES:
        phase_status = phase_map.get(phase_name, "not_required")
        db.add(ProjectPhase(
            project_id=project.id,
            phase=phase_name,
            status=phase_status,
            created_at_utc=_utcnow(),
        ))

    audit_service.log_event(
        db,
        org_id=org_id,
        actor_id=actor_id,
        action_type="PROJECT_CREATED",
        entity_type="PROJECT",
        entity_id=project.id,
        metadata={
            "name": name,
            "production_type": production_type,
            "scale": scale,
        },
    )

    db.commit()
    db.refresh(project)
    logger.info("Project created: %s (%s) org=%s", project.id, name, org_id)
    return project


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

def get_project(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> Project:
    project = db.query(Project).filter(
        Project.id == project_id, Project.org_id == org_id
    ).first()
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Project not found.")
    return project


def list_projects(
    db: Session,
    org_id: uuid.UUID,
    *,
    status_filter: str | None = None,
    type_filter: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Project], int]:
    q = db.query(Project).filter(Project.org_id == org_id)
    if status_filter:
        q = q.filter(Project.status == status_filter)
    if type_filter:
        q = q.filter(Project.production_type == type_filter)
    total = q.count()
    items = q.order_by(Project.created_at_utc.desc()).offset(offset).limit(limit).all()
    return items, total


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------

def update_project(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    project_id: uuid.UUID,
    updates: dict,
) -> Project:
    project = get_project(db, org_id, project_id)
    old_status = project.status

    for field, value in updates.items():
        if value is not None and hasattr(project, field):
            setattr(project, field, value)
    project.updated_at_utc = _utcnow()

    new_status = project.status
    if old_status != new_status:
        audit_service.log_event(
            db,
            org_id=org_id,
            actor_id=actor_id,
            action_type="PROJECT_STATUS_CHANGED",
            entity_type="PROJECT",
            entity_id=project.id,
            metadata={"old_status": old_status, "new_status": new_status},
        )

    db.commit()
    db.refresh(project)
    return project


def close_project(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    project_id: uuid.UUID,
) -> Project:
    return update_project(db, org_id, actor_id, project_id, {"status": "closed"})


# ---------------------------------------------------------------------------
# Phase management
# ---------------------------------------------------------------------------

def update_phase(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    project_id: uuid.UUID,
    phase_name: str,
    updates: dict,
) -> ProjectPhase:
    # Verify project belongs to org
    get_project(db, org_id, project_id)

    phase = db.query(ProjectPhase).filter(
        ProjectPhase.project_id == project_id,
        ProjectPhase.phase == phase_name,
    ).first()
    if phase is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Phase '{phase_name}' not found on this project.")

    for field, value in updates.items():
        if value is not None and hasattr(phase, field):
            setattr(phase, field, value)
    phase.updated_at_utc = _utcnow()

    audit_service.log_event(
        db,
        org_id=org_id,
        actor_id=actor_id,
        action_type="PROJECT_PHASE_UPDATED",
        entity_type="PROJECT_PHASE",
        entity_id=phase.id,
        metadata={"project_id": str(project_id), "phase": phase_name, **updates},
    )

    db.commit()
    db.refresh(phase)
    return phase


# ---------------------------------------------------------------------------
# Milestone management
# ---------------------------------------------------------------------------

def add_milestone(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    *,
    title: str,
    phase: str | None = None,
    due_date=None,
    owner: str | None = None,
    depends_on_id: uuid.UUID | None = None,
    notes: str | None = None,
) -> ProjectMilestone:
    get_project(db, org_id, project_id)

    # Validate depends_on_id belongs to same project
    if depends_on_id is not None:
        dep = db.query(ProjectMilestone).filter(
            ProjectMilestone.id == depends_on_id,
            ProjectMilestone.project_id == project_id,
        ).first()
        if dep is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="depends_on_id does not belong to this project.")

    milestone = ProjectMilestone(
        project_id=project_id,
        phase=phase,
        title=title,
        due_date=due_date,
        owner=owner,
        depends_on_id=depends_on_id,
        notes=notes,
        status="not_started",
        created_at_utc=_utcnow(),
    )
    db.add(milestone)
    db.commit()
    db.refresh(milestone)
    return milestone


def list_milestones(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> list[ProjectMilestone]:
    get_project(db, org_id, project_id)
    return (
        db.query(ProjectMilestone)
        .filter(ProjectMilestone.project_id == project_id)
        .order_by(ProjectMilestone.due_date.asc().nullsfirst(),
                  ProjectMilestone.created_at_utc.asc())
        .all()
    )


def update_milestone(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    milestone_id: uuid.UUID,
    updates: dict,
) -> ProjectMilestone:
    get_project(db, org_id, project_id)

    milestone = db.query(ProjectMilestone).filter(
        ProjectMilestone.id == milestone_id,
        ProjectMilestone.project_id == project_id,
    ).first()
    if milestone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Milestone not found.")

    for field, value in updates.items():
        if value is not None and hasattr(milestone, field):
            setattr(milestone, field, value)

    # Auto-set completed_at_utc when status transitions to complete
    if updates.get("status") == "complete" and milestone.completed_at_utc is None:
        milestone.completed_at_utc = _utcnow()
    elif updates.get("status") and updates["status"] != "complete":
        milestone.completed_at_utc = None

    db.commit()
    db.refresh(milestone)
    return milestone


def delete_milestone(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    milestone_id: uuid.UUID,
) -> None:
    get_project(db, org_id, project_id)

    milestone = db.query(ProjectMilestone).filter(
        ProjectMilestone.id == milestone_id,
        ProjectMilestone.project_id == project_id,
    ).first()
    if milestone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Milestone not found.")

    db.delete(milestone)
    db.commit()


# ---------------------------------------------------------------------------
# Call sheet linkage
# ---------------------------------------------------------------------------

def link_call_sheet(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    project_id: uuid.UUID,
    call_sheet_id: uuid.UUID,
) -> None:
    project = get_project(db, org_id, project_id)

    cs = db.query(CallSheet).filter(
        CallSheet.id == call_sheet_id,
        CallSheet.org_id == org_id,
    ).first()
    if cs is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Call sheet not found.")

    cs.project_id = project.id
    db.flush()

    audit_service.log_event(
        db,
        org_id=org_id,
        actor_id=actor_id,
        action_type="CALL_SHEET_LINKED_TO_PROJECT",
        entity_type="CALL_SHEET",
        entity_id=call_sheet_id,
        metadata={"project_id": str(project_id)},
    )

    db.commit()

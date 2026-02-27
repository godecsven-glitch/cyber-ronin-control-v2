"""Project crew roster + deliverables service — Sprint 2.

All writes are scoped to a specific project/org pair.
The caller is responsible for org ownership checks before calling these functions.
"""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from database.models import Deliverable, Project, ProjectCrewMember


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _get_project(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> Project:
    p = db.query(Project).filter(
        Project.id == project_id,
        Project.org_id == org_id,
    ).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Project not found.")
    return p


def _get_crew_member(
    db: Session, project_id: uuid.UUID, member_id: uuid.UUID
) -> ProjectCrewMember:
    m = db.query(ProjectCrewMember).filter(
        ProjectCrewMember.id == member_id,
        ProjectCrewMember.project_id == project_id,
    ).first()
    if not m:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Crew member not found.")
    return m


def _get_deliverable(
    db: Session, project_id: uuid.UUID, deliverable_id: uuid.UUID
) -> Deliverable:
    d = db.query(Deliverable).filter(
        Deliverable.id == deliverable_id,
        Deliverable.project_id == project_id,
    ).first()
    if not d:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Deliverable not found.")
    return d


# ---------------------------------------------------------------------------
# Crew Roster
# ---------------------------------------------------------------------------

def create_crew_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    name: str,
    role: str,
    department: str,
    email: str | None = None,
    phone: str | None = None,
    day_rate: float | None = None,
    weekly_rate: float | None = None,
    contract_type: str | None = None,
    contract_status: str = "pending",
    start_date=None,
    end_date=None,
    union_affiliation: str | None = None,
    notes: str | None = None,
) -> ProjectCrewMember:
    _get_project(db, org_id, project_id)
    member = ProjectCrewMember(
        project_id=project_id,
        name=name,
        role=role,
        department=department,
        email=email,
        phone=phone,
        day_rate=day_rate,
        weekly_rate=weekly_rate,
        contract_type=contract_type,
        contract_status=contract_status,
        start_date=start_date,
        end_date=end_date,
        union_affiliation=union_affiliation,
        notes=notes,
        created_at_utc=_utcnow(),
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_crew(
    db: Session, org_id: uuid.UUID, project_id: uuid.UUID
) -> list[ProjectCrewMember]:
    _get_project(db, org_id, project_id)
    return (
        db.query(ProjectCrewMember)
        .filter(ProjectCrewMember.project_id == project_id)
        .order_by(
            ProjectCrewMember.department.asc(),
            ProjectCrewMember.name.asc(),
        )
        .all()
    )


def get_crew_summary(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> dict:
    """Return crew totals grouped by department and contract status."""
    _get_project(db, org_id, project_id)
    members = list_crew(db, org_id, project_id)

    dept_map: dict[str, dict] = {}
    status_map: dict[str, int] = {}
    total_labor = 0.0

    for m in members:
        # Department aggregation
        dept = m.department
        if dept not in dept_map:
            dept_map[dept] = {"count": 0, "signed_count": 0, "estimated_cost": 0.0}
        dept_map[dept]["count"] += 1
        if m.contract_status == "signed":
            dept_map[dept]["signed_count"] += 1

        # Estimate: weekly_rate preferred; fallback day_rate × 5
        if m.weekly_rate is not None:
            dept_map[dept]["estimated_cost"] += float(m.weekly_rate)
            total_labor += float(m.weekly_rate)
        elif m.day_rate is not None:
            dept_map[dept]["estimated_cost"] += float(m.day_rate) * 5
            total_labor += float(m.day_rate) * 5

        # Contract status aggregation
        cs = m.contract_status
        status_map[cs] = status_map.get(cs, 0) + 1

    signed_count = status_map.get("signed", 0)
    unsigned_count = len(members) - signed_count

    by_department = [
        {
            "department": dept,
            "count": v["count"],
            "signed_count": v["signed_count"],
            "estimated_cost": round(v["estimated_cost"], 2),
        }
        for dept, v in sorted(dept_map.items())
    ]

    return {
        "project_id": project_id,
        "total": len(members),
        "signed_count": signed_count,
        "unsigned_count": unsigned_count,
        "estimated_labor_cost": round(total_labor, 2),
        "by_department": by_department,
        "by_contract_status": status_map,
    }


def update_crew_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    updates: dict,
) -> ProjectCrewMember:
    _get_project(db, org_id, project_id)
    member = _get_crew_member(db, project_id, member_id)
    for field, value in updates.items():
        setattr(member, field, value)
    member.updated_at_utc = _utcnow()
    db.commit()
    db.refresh(member)
    return member


def delete_crew_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
) -> None:
    _get_project(db, org_id, project_id)
    member = _get_crew_member(db, project_id, member_id)
    db.delete(member)
    db.commit()


# ---------------------------------------------------------------------------
# Deliverables
# ---------------------------------------------------------------------------

def create_deliverable(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    title: str,
    platform: str,
    format: str | None = None,
    resolution: str | None = None,
    frame_rate: str | None = None,
    aspect_ratio: str | None = None,
    duration_seconds: int | None = None,
    deadline=None,
    assigned_to: str | None = None,
    status: str = "pending",
    notes: str | None = None,
) -> Deliverable:
    _get_project(db, org_id, project_id)
    d = Deliverable(
        project_id=project_id,
        title=title,
        platform=platform,
        format=format,
        resolution=resolution,
        frame_rate=frame_rate,
        aspect_ratio=aspect_ratio,
        duration_seconds=duration_seconds,
        deadline=deadline,
        assigned_to=assigned_to,
        status=status,
        notes=notes,
        created_at_utc=_utcnow(),
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


def list_deliverables(
    db: Session, org_id: uuid.UUID, project_id: uuid.UUID
) -> list[Deliverable]:
    _get_project(db, org_id, project_id)
    return (
        db.query(Deliverable)
        .filter(Deliverable.project_id == project_id)
        .order_by(
            Deliverable.deadline.asc().nulls_last(),
            Deliverable.title.asc(),
        )
        .all()
    )


def update_deliverable(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    deliverable_id: uuid.UUID,
    updates: dict,
) -> Deliverable:
    _get_project(db, org_id, project_id)
    d = _get_deliverable(db, project_id, deliverable_id)
    for field, value in updates.items():
        setattr(d, field, value)
    d.updated_at_utc = _utcnow()
    db.commit()
    db.refresh(d)
    return d


def delete_deliverable(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    deliverable_id: uuid.UUID,
) -> None:
    _get_project(db, org_id, project_id)
    d = _get_deliverable(db, project_id, deliverable_id)
    db.delete(d)
    db.commit()

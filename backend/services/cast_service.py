"""Cast service — Sprint 3B.

Manages project-scoped cast members: booking status, character assignments,
rates, union status, and agent contact information.
All functions are org + project scoped. Callers must validate org access first.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.models import CastMember, Project


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _get_project(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> Project:
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.org_id == org_id,
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def _get_cast_member(db: Session, project_id: uuid.UUID, member_id: uuid.UUID) -> CastMember:
    member = db.query(CastMember).filter(
        CastMember.id == member_id,
        CastMember.project_id == project_id,
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Cast member not found")
    return member


def create_cast_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    name: str,
    character_name: str | None = None,
    role_type: str = "supporting",
    status: str = "enquiry",
    union_status: str | None = None,
    day_rate: float | None = None,
    guaranteed_days: int | None = None,
    agent_name: str | None = None,
    agent_email: str | None = None,
    agent_phone: str | None = None,
    notes: str | None = None,
) -> CastMember:
    """Add a cast member to a project."""
    _get_project(db, org_id, project_id)

    member = CastMember(
        project_id=project_id,
        name=name,
        character_name=character_name,
        role_type=role_type,
        status=status,
        union_status=union_status,
        day_rate=Decimal(str(day_rate)) if day_rate is not None else None,
        guaranteed_days=guaranteed_days,
        agent_name=agent_name,
        agent_email=agent_email,
        agent_phone=agent_phone,
        notes=notes,
        created_at_utc=_utcnow(),
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_cast(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> list[CastMember]:
    """List all cast members for a project, ordered by role_type then name."""
    _get_project(db, org_id, project_id)

    # Role priority order for display
    role_order = ["lead", "supporting", "day_player", "stunt", "voice", "extra", "other"]
    members = (
        db.query(CastMember)
        .filter(CastMember.project_id == project_id)
        .order_by(CastMember.name)
        .all()
    )
    # Sort by role priority, then name
    members.sort(key=lambda m: (
        role_order.index(m.role_type) if m.role_type in role_order else len(role_order),
        m.name,
    ))
    return members


def get_cast_summary(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> dict:
    """Return booking status summary and estimated talent cost."""
    members = list_cast(db, org_id, project_id)

    by_status: dict[str, int] = {}
    by_role: dict[str, int] = {}
    estimated_cost = Decimal("0")

    for m in members:
        by_status[m.status] = by_status.get(m.status, 0) + 1
        by_role[m.role_type] = by_role.get(m.role_type, 0) + 1

        if m.day_rate and m.guaranteed_days:
            estimated_cost += Decimal(str(m.day_rate)) * m.guaranteed_days

    return {
        "total": len(members),
        "confirmed": by_status.get("confirmed", 0),
        "offered": by_status.get("offered", 0),
        "enquiry": by_status.get("enquiry", 0),
        "declined": by_status.get("declined", 0),
        "released": by_status.get("released", 0),
        "estimated_talent_cost": float(estimated_cost),
        "by_role": by_role,
        "by_status": by_status,
    }


def update_cast_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
    updates: dict,
) -> CastMember:
    """Update cast member fields. Only provided keys are changed."""
    _get_project(db, org_id, project_id)
    member = _get_cast_member(db, project_id, member_id)

    allowed = {
        "name", "character_name", "role_type", "status", "union_status",
        "day_rate", "guaranteed_days",
        "agent_name", "agent_email", "agent_phone", "notes",
    }
    for key, value in updates.items():
        if key in allowed:
            if key == "day_rate" and value is not None:
                value = Decimal(str(value))
            setattr(member, key, value)

    member.updated_at_utc = _utcnow()
    db.commit()
    db.refresh(member)
    return member


def delete_cast_member(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    member_id: uuid.UUID,
) -> None:
    """Delete a cast member."""
    _get_project(db, org_id, project_id)
    member = _get_cast_member(db, project_id, member_id)
    db.delete(member)
    db.commit()

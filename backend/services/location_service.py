"""ProjectLocation service — Sprint 3A.

Manages project-scoped shoot locations with permit tracking.
All functions are org + project scoped. Callers must validate org access first.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.models import ProjectLocation, Project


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


def _get_location(db: Session, project_id: uuid.UUID, location_id: uuid.UUID) -> ProjectLocation:
    loc = db.query(ProjectLocation).filter(
        ProjectLocation.id == location_id,
        ProjectLocation.project_id == project_id,
    ).first()
    if not loc:
        raise HTTPException(status_code=404, detail="ProjectLocation not found")
    return loc


def create_location(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    name: str,
    location_type: str = "primary",
    address: str | None = None,
    city: str | None = None,
    country: str | None = None,
    permit_status: str = "not_required",
    permit_notes: str | None = None,
    contact_name: str | None = None,
    contact_phone: str | None = None,
    contact_email: str | None = None,
    parking_notes: str | None = None,
    access_notes: str | None = None,
    notes: str | None = None,
) -> ProjectLocation:
    """Create a new location for a project."""
    _get_project(db, org_id, project_id)

    loc = ProjectLocation(
        project_id=project_id,
        name=name,
        location_type=location_type,
        address=address,
        city=city,
        country=country,
        permit_status=permit_status,
        permit_notes=permit_notes,
        contact_name=contact_name,
        contact_phone=contact_phone,
        contact_email=contact_email,
        parking_notes=parking_notes,
        access_notes=access_notes,
        notes=notes,
        created_at_utc=_utcnow(),
    )
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc


def list_locations(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> list[ProjectLocation]:
    """List all locations for a project, ordered by type then name."""
    _get_project(db, org_id, project_id)
    return (
        db.query(ProjectLocation)
        .filter(ProjectLocation.project_id == project_id)
        .order_by(ProjectLocation.location_type, ProjectLocation.name)
        .all()
    )


def get_location(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    location_id: uuid.UUID,
) -> ProjectLocation:
    """Get a single location by ID."""
    _get_project(db, org_id, project_id)
    return _get_location(db, project_id, location_id)


def update_location(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    location_id: uuid.UUID,
    updates: dict,
) -> ProjectLocation:
    """Update location fields. Only provided keys are changed."""
    _get_project(db, org_id, project_id)
    loc = _get_location(db, project_id, location_id)

    allowed = {
        "name", "location_type", "address", "city", "country",
        "permit_status", "permit_notes",
        "contact_name", "contact_phone", "contact_email",
        "parking_notes", "access_notes", "notes",
    }
    for key, value in updates.items():
        if key in allowed:
            setattr(loc, key, value)

    loc.updated_at_utc = _utcnow()
    db.commit()
    db.refresh(loc)
    return loc


def delete_location(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    location_id: uuid.UUID,
) -> None:
    """Delete a location."""
    _get_project(db, org_id, project_id)
    loc = _get_location(db, project_id, location_id)
    db.delete(loc)
    db.commit()


def get_permit_summary(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> dict:
    """Return permit status counts for a project's locations."""
    locations = list_locations(db, org_id, project_id)

    summary: dict[str, int] = {
        "total": len(locations),
        "not_required": 0,
        "pending": 0,
        "applied": 0,
        "approved": 0,
        "denied": 0,
    }
    for loc in locations:
        status = loc.permit_status or "not_required"
        summary[status] = summary.get(status, 0) + 1

    # Flag: any location with permit required but not yet approved
    summary["permits_outstanding"] = (
        summary["pending"] + summary["applied"] + summary["denied"]
    )
    return summary

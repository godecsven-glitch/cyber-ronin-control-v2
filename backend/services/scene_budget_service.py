"""Scene breakdown + line-item budget service — Sprint 1.

All writes are scoped to a specific project/org pair.
The caller is responsible for org ownership checks before calling these functions.
"""

import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from database.models import BudgetLine, Project, SceneBreakdown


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


def _get_scene(db: Session, project_id: uuid.UUID, scene_id: uuid.UUID) -> SceneBreakdown:
    s = db.query(SceneBreakdown).filter(
        SceneBreakdown.id == scene_id,
        SceneBreakdown.project_id == project_id,
    ).first()
    if not s:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Scene not found.")
    return s


def _get_budget_line(db: Session, project_id: uuid.UUID, line_id: uuid.UUID) -> BudgetLine:
    bl = db.query(BudgetLine).filter(
        BudgetLine.id == line_id,
        BudgetLine.project_id == project_id,
    ).first()
    if not bl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Budget line not found.")
    return bl


# ---------------------------------------------------------------------------
# Scene Breakdown
# ---------------------------------------------------------------------------

def create_scene(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    scene_number: str,
    int_ext: str,
    location: str,
    description: str,
    day_night: str = "D",
    pages: float | None = None,
    cast_ids: list | None = None,
    shoot_day: int | None = None,
    order_in_day: int | None = None,
) -> SceneBreakdown:
    _get_project(db, org_id, project_id)
    scene = SceneBreakdown(
        project_id=project_id,
        scene_number=scene_number,
        int_ext=int_ext,
        location=location,
        description=description,
        day_night=day_night,
        pages=pages,
        cast_ids=cast_ids or [],
        shoot_day=shoot_day,
        order_in_day=order_in_day,
        created_at_utc=_utcnow(),
    )
    db.add(scene)
    db.commit()
    db.refresh(scene)
    return scene


def list_scenes(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> list[SceneBreakdown]:
    _get_project(db, org_id, project_id)
    return (
        db.query(SceneBreakdown)
        .filter(SceneBreakdown.project_id == project_id)
        .order_by(
            SceneBreakdown.shoot_day.asc().nulls_last(),
            SceneBreakdown.order_in_day.asc().nulls_last(),
            SceneBreakdown.scene_number.asc(),
        )
        .all()
    )


def update_scene(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
    updates: dict,
) -> SceneBreakdown:
    _get_project(db, org_id, project_id)
    scene = _get_scene(db, project_id, scene_id)
    for field, value in updates.items():
        setattr(scene, field, value)
    db.commit()
    db.refresh(scene)
    return scene


def delete_scene(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
) -> None:
    _get_project(db, org_id, project_id)
    scene = _get_scene(db, project_id, scene_id)
    db.delete(scene)
    db.commit()


def get_shoot_schedule(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> dict:
    """Return scenes grouped by shoot_day, ordered by day then order_in_day."""
    project = _get_project(db, org_id, project_id)
    scenes = list_scenes(db, org_id, project_id)

    # Group
    days: dict[int | None, list[SceneBreakdown]] = {}
    for s in scenes:
        key = s.shoot_day
        days.setdefault(key, []).append(s)

    # Build day groups — scheduled days first (sorted), unscheduled last
    scheduled_keys = sorted(k for k in days if k is not None)
    ordered_keys = scheduled_keys + ([None] if None in days else [])

    day_groups = []
    for key in ordered_keys:
        group_scenes = days[key]
        total_pages = float(sum(s.pages or 0 for s in group_scenes))
        day_groups.append({
            "shoot_day": key,
            "scenes": group_scenes,
            "total_pages": total_pages,
        })

    total_scenes = len(scenes)
    total_pages = float(sum(s.pages or 0 for s in scenes))
    unscheduled_count = len(days.get(None, []))

    return {
        "project_id": project_id,
        "days": day_groups,
        "total_scenes": total_scenes,
        "total_pages": total_pages,
        "unscheduled_count": unscheduled_count,
    }


# ---------------------------------------------------------------------------
# Budget Lines
# ---------------------------------------------------------------------------

def create_budget_line(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    category: str,
    description: str,
    qty: float,
    rate: float,
    unit: str | None = None,
    actual_cost: float | None = None,
    notes: str | None = None,
    sort_order: int = 0,
) -> BudgetLine:
    _get_project(db, org_id, project_id)
    total = round(qty * rate, 2)
    line = BudgetLine(
        project_id=project_id,
        category=category,
        description=description,
        qty=qty,
        unit=unit,
        rate=rate,
        total=total,
        actual_cost=actual_cost,
        notes=notes,
        sort_order=sort_order,
        created_at_utc=_utcnow(),
    )
    db.add(line)
    db.commit()
    db.refresh(line)
    return line


def list_budget_lines(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
) -> list[BudgetLine]:
    _get_project(db, org_id, project_id)
    return (
        db.query(BudgetLine)
        .filter(BudgetLine.project_id == project_id)
        .order_by(BudgetLine.category.asc(), BudgetLine.sort_order.asc(),
                  BudgetLine.created_at_utc.asc())
        .all()
    )


def get_budget_summary(db: Session, org_id: uuid.UUID, project_id: uuid.UUID) -> dict:
    """Return lines plus per-category totals and overall variance."""
    project = _get_project(db, org_id, project_id)
    lines = list_budget_lines(db, org_id, project_id)

    category_map: dict[str, dict] = {}
    for line in lines:
        cat = line.category
        if cat not in category_map:
            category_map[cat] = {"estimated": 0.0, "actual": 0.0, "line_count": 0}
        category_map[cat]["estimated"] += float(line.total)
        category_map[cat]["actual"] += float(line.actual_cost or 0)
        category_map[cat]["line_count"] += 1

    categories = [
        {"category": cat, **totals}
        for cat, totals in sorted(category_map.items())
    ]

    estimated_total = sum(c["estimated"] for c in categories)
    actual_total = sum(c["actual"] for c in categories)

    return {
        "project_id": project_id,
        "currency": project.currency,
        "estimated_total": round(estimated_total, 2),
        "actual_total": round(actual_total, 2),
        "variance": round(actual_total - estimated_total, 2),
        "categories": categories,
        "lines": lines,
    }


def update_budget_line(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    line_id: uuid.UUID,
    updates: dict,
) -> BudgetLine:
    _get_project(db, org_id, project_id)
    line = _get_budget_line(db, project_id, line_id)
    for field, value in updates.items():
        setattr(line, field, value)
    # Recompute total if qty or rate changed
    if "qty" in updates or "rate" in updates:
        line.total = round(float(line.qty) * float(line.rate), 2)
    line.updated_at_utc = _utcnow()
    db.commit()
    db.refresh(line)
    return line


def delete_budget_line(
    db: Session,
    org_id: uuid.UUID,
    project_id: uuid.UUID,
    line_id: uuid.UUID,
) -> None:
    _get_project(db, org_id, project_id)
    line = _get_budget_line(db, project_id, line_id)
    db.delete(line)
    db.commit()

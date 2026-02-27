"""Org Readiness Index — Phase 23B/23C.

calculate_org_readiness():
  1. Fetch previous snapshot (for alert transition detection).
  2. Fetch all CallSheets in the org that have a readiness_snapshot.
  3. Zero projects → score 0, state RED.
  4. Equal-weighted average of project readiness scores.
  5. Apply RED multiplier (×0.9) if any project is RED (score < 50).
  6. Apply YELLOW multiplier (×0.95) if >30% of projects are YELLOW.
  7. Clamp to 0–100, round to integer, classify state.
  8. Insert OrgReadinessSnapshot (append-only — never update existing rows).
  9. Emit ORG_READINESS_SNAPSHOT_CREATED audit event.
  10. Alert trigger — create OrgAlert only on state transition INTO RED:
       previous state != RED  AND  new state == RED
      Repeated RED calculations do NOT create new alerts (prevents spam).
  11. Commit and return the snapshot.

Rules enforced here:
  - No UPDATE on OrgReadinessSnapshot — every call creates a new row.
  - All timestamps are UTC.
  - Snapshot, audit, and alert (if any) are flushed atomically before commit.
"""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from backend.services.audit_service import log_event
from core.constants import (
    ORG_READINESS_CALCULATION_VERSION,
    ORG_READINESS_STATE_GREEN,
    ORG_READINESS_STATE_YELLOW,
)
from database.models import CallSheet, OrgAlert, OrgReadinessSnapshot


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _project_state(score: float) -> str:
    """Classify a single project readiness score into a state band."""
    if score >= ORG_READINESS_STATE_GREEN:
        return "GREEN"
    if score >= ORG_READINESS_STATE_YELLOW:
        return "YELLOW"
    return "RED"


def _org_state(score: int) -> str:
    """Classify the final org aggregate score into a state band."""
    if score >= ORG_READINESS_STATE_GREEN:
        return "GREEN"
    if score >= ORG_READINESS_STATE_YELLOW:
        return "YELLOW"
    return "RED"


def _create_red_alert(
    db: Session,
    *,
    org_id: uuid.UUID,
    previous_snapshot: Optional[OrgReadinessSnapshot],
    current_score: int,
) -> None:
    """Insert an OrgAlert and emit ALERT_CREATED audit event.

    Called only when the org transitions INTO the RED state.
    Never called for repeated-RED calculations.
    """
    prev_score = (
        float(previous_snapshot.readiness_score) if previous_snapshot else 0.0
    )

    alert = OrgAlert(
        org_id=org_id,
        previous_score=prev_score,
        current_score=float(current_score),
        severity="CRITICAL",
        reason="ORG_ENTERED_RED",
        metadata_json={
            "previous_score": prev_score if previous_snapshot else None,
            "new_score": current_score,
        },
    )
    db.add(alert)

    log_event(
        db,
        org_id=org_id,
        actor_id=None,  # system event
        action_type="ALERT_CREATED",
        entity_type="ALERT",
        entity_id=alert.id,
        metadata={"severity": "CRITICAL", "reason": "ORG_ENTERED_RED"},
    )


# ---------------------------------------------------------------------------
# Core service function
# ---------------------------------------------------------------------------

def calculate_org_readiness(
    db: Session,
    *,
    org_id: uuid.UUID,
    actor_id: Optional[uuid.UUID] = None,
) -> OrgReadinessSnapshot:
    """Compute org-level readiness and persist an immutable snapshot.

    Args:
        db:       Active SQLAlchemy session.
        org_id:   Organisation to calculate for.
        actor_id: User who triggered the calculation (None = API-key / system path).

    Returns:
        Newly created OrgReadinessSnapshot (committed, refreshed).

    Raises:
        Any SQLAlchemy exception: propagated unchanged.
    """
    # 1. Fetch the most recent previous snapshot (before this calculation).
    #    Must happen before inserting the new snapshot so we get a clean comparison.
    previous_snapshot: Optional[OrgReadinessSnapshot] = (
        db.query(OrgReadinessSnapshot)
        .filter(OrgReadinessSnapshot.org_id == org_id)
        .order_by(OrgReadinessSnapshot.timestamp_utc.desc())
        .first()
    )
    previous_state: Optional[str] = (
        previous_snapshot.state if previous_snapshot else None
    )

    # 2. Fetch all call sheets in org that have a readiness snapshot
    call_sheets = (
        db.query(CallSheet)
        .filter(
            CallSheet.org_id == org_id,
            CallSheet.readiness_snapshot.isnot(None),
        )
        .all()
    )

    # 3. Zero projects → score 0, state RED
    if not call_sheets:
        final_score = 0
        state = "RED"
        breakdown: dict = {
            "project_scores": [],
            "base_score": 0,
            "multipliers_applied": {"red_penalty": False, "yellow_penalty": False},
            "final_score": 0,
            "project_count": 0,
        }
    else:
        # 4. Extract per-project scores
        project_entries = []
        for cs in call_sheets:
            raw = cs.readiness_snapshot or {}
            project_score = float(raw.get("readiness_score", 0.0))
            project_entries.append({
                "call_sheet_id": str(cs.id),
                "score": project_score,
                "state": _project_state(project_score),
            })

        total = len(project_entries)
        scores = [p["score"] for p in project_entries]
        base_score = sum(scores) / total

        # 5–6. Determine and apply penalty multipliers
        red_count = sum(1 for p in project_entries if p["state"] == "RED")
        yellow_count = sum(1 for p in project_entries if p["state"] == "YELLOW")

        red_penalty = red_count > 0
        yellow_penalty = (yellow_count / total) > 0.30

        multiplier = 1.0
        if red_penalty:
            multiplier *= 0.9
        if yellow_penalty:
            multiplier *= 0.95

        # 7. Final score: clamp → round → classify
        final_score = round(max(0.0, min(100.0, base_score * multiplier)))
        state = _org_state(final_score)

        breakdown = {
            "project_scores": project_entries,
            "base_score": round(base_score, 2),
            "multipliers_applied": {
                "red_penalty": red_penalty,
                "yellow_penalty": yellow_penalty,
            },
            "final_score": final_score,
            "project_count": total,
        }

    # 8. Insert snapshot — append-only, no UPDATE ever
    snapshot = OrgReadinessSnapshot(
        org_id=org_id,
        readiness_score=float(final_score),
        state=state,
        breakdown_json=breakdown,
        project_count=len(call_sheets),
        calculation_version=ORG_READINESS_CALCULATION_VERSION,
    )
    db.add(snapshot)

    # 9. Snapshot audit event — flushed atomically with the snapshot row
    log_event(
        db,
        org_id=org_id,
        actor_id=actor_id,
        action_type="ORG_READINESS_SNAPSHOT_CREATED",
        entity_type="ORGANIZATION",
        entity_id=snapshot.id,
        metadata={
            "score": final_score,
            "state": state,
            "project_count": len(call_sheets),
        },
    )

    # 10. Alert trigger — only on state transition INTO RED.
    #     - First calculation that's RED: previous_state=None → create alert.
    #     - YELLOW/GREEN → RED: previous_state != "RED" → create alert.
    #     - RED → RED: previous_state == "RED" → NO alert (prevents spam).
    if state == "RED" and (previous_state is None or previous_state != "RED"):
        _create_red_alert(
            db,
            org_id=org_id,
            previous_snapshot=previous_snapshot,
            current_score=final_score,
        )

    # 11. Commit and return
    db.commit()
    db.refresh(snapshot)
    return snapshot

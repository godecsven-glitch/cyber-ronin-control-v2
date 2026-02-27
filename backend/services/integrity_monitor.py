"""Integrity Monitor — Real-Time Readiness Drift Detection (Phase 19).

Triggered after every domain write (crew / equipment / risk / location / budget).
Compares new readiness score against the previously cached score.
Persists an IntegrityEvent when drift exceeds configured thresholds.

Rules:
  abs(delta) >= DRIFT_CRITICAL_THRESHOLD → severity "critical"
  abs(delta) >= DRIFT_WARNING_THRESHOLD  → severity "warning"
  abs(delta) < DRIFT_WARNING_THRESHOLD   → no event (silent)
  no previous snapshot                   → store baseline, no event

No AI. No async. Deterministic only.
"""

import uuid

from sqlalchemy.orm import Session

from backend.services.readiness_engine import ReadinessEngine
from backend.services.validation_engine import ValidationEngine
from core.constants import DRIFT_CRITICAL_THRESHOLD, DRIFT_WARNING_THRESHOLD
from database.models import CallSheet, IntegrityEvent


class IntegrityMonitor:
    """
    Detects and persists significant readiness score drift events.

    Injected into CallSheetService. Called after every domain mutation.
    """

    def __init__(self, readiness_engine: ReadinessEngine | None = None):
        self._readiness_engine = readiness_engine or ReadinessEngine(ValidationEngine())

    def handle_domain_change(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        domain: str,
    ) -> IntegrityEvent | None:
        """
        Recalculate readiness and detect drift after a domain mutation.

        Args:
            db:              Active SQLAlchemy session.
            call_sheet_id:   UUID of the mutated call sheet.
            domain:          Name of the domain that changed
                             ("crew" | "contract" | "location" |
                              "equipment" | "budget" | "risk").

        Returns:
            IntegrityEvent if drift exceeded a threshold, else None.
        """
        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet is None:
            return None

        # Read previous score from cached snapshot
        previous_snapshot = call_sheet.readiness_snapshot
        previous_score: float | None = (
            previous_snapshot.get("readiness_score") if previous_snapshot else None
        )

        # Recalculate readiness with fresh data
        result = self._readiness_engine.calculate(db, call_sheet_id)
        new_score = result.readiness_score

        # Always update the cached readiness snapshot
        call_sheet.readiness_snapshot = result.to_dict()

        if previous_score is None:
            # No baseline yet — store initial score, skip event
            db.commit()
            return None

        delta = new_score - previous_score
        abs_delta = abs(delta)

        if abs_delta >= DRIFT_CRITICAL_THRESHOLD:
            severity = "critical"
        elif abs_delta >= DRIFT_WARNING_THRESHOLD:
            severity = "warning"
        else:
            # Below warning threshold — commit updated snapshot, no event
            db.commit()
            return None

        event = IntegrityEvent(
            call_sheet_id=call_sheet_id,
            production_id=call_sheet.production_id,
            previous_score=previous_score,
            new_score=new_score,
            delta=delta,
            triggered_domain=domain,
            severity=severity,
        )
        db.add(event)
        db.commit()
        return event

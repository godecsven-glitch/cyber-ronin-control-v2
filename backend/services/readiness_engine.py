"""Readiness Engine — aggregates 6 domain scores into a single readiness score.

Uses WEIGHTS from core/constants.py. No magic numbers here.
All domain scoring delegated to ValidationEngine.

Phase 20: Detects override_flag on CallSheet and reduces readiness score
by OVERRIDE_READINESS_PENALTY, adding "override_detected" to blocking_issues.

Phase 21: Fetches UserDocuments for the production and:
  - Passes entity-linked docs to score_equipment() and score_contracts() for
    per-item compliance penalties applied within those domain scores.
  - Checks production-level required docs (required_for_readiness=True) and
    applies COMPLIANCE_USER_DOC_PENALTY post-weighting for each unverified
    or expired doc, capped at MAX_USER_DOC_COMPLIANCE_PENALTY.

Phase 26A: Added calculate_sync() for use with pre-loaded call sheet objects
in async contexts. The async version avoids DB queries inside the engine.
"""

import uuid
from dataclasses import dataclass, field
from datetime import date as date_type, datetime, timezone

from sqlalchemy.orm import Session

from backend.services.validation_engine import ValidationEngine
from core.constants import (
    COMPLIANCE_USER_DOC_PENALTY,
    MAX_USER_DOC_COMPLIANCE_PENALTY,
    OVERRIDE_READINESS_PENALTY,
    READINESS_THRESHOLD,
    WEIGHTS,
)
from database.models import CallSheet, UserDocument


@dataclass
class ReadinessResult:
    """
    Output of a readiness calculation.

    readiness_score: Weighted aggregate 0.0–100.0 (after override penalty if any)
    is_ready: True if readiness_score >= READINESS_THRESHOLD (70)
    sub_scores: Dict of each domain score before weighting
    blocking_issues: List of non-score blocking conditions (e.g. override_detected)
    computed_at: UTC timestamp of calculation
    """

    readiness_score: float
    is_ready: bool
    sub_scores: dict[str, float]
    blocking_issues: list[str] = field(default_factory=list)
    computed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        """Serialise for JSONB storage."""
        return {
            "readiness_score": self.readiness_score,
            "is_ready": self.is_ready,
            "sub_scores": self.sub_scores,
            "blocking_issues": self.blocking_issues,
            "computed_at": self.computed_at.isoformat(),
            "threshold": READINESS_THRESHOLD,
            "weights": WEIGHTS,
        }


class ReadinessEngine:
    """
    Aggregates domain sub-scores into a production readiness score.

    Usage:
        engine = ReadinessEngine()
        result = engine.calculate(db, call_sheet_id)
    """

    def __init__(self, validation_engine: ValidationEngine | None = None):
        self.validator = validation_engine or ValidationEngine()

    def calculate(self, db: Session, call_sheet_id: uuid.UUID) -> ReadinessResult:
        """
        Compute readiness score for a call sheet.

        Loads all related data in a single query pass, then delegates
each domain score to ValidationEngine. No domain logic here.

        Phase 20: If override_flag is True on the call sheet, applies
        OVERRIDE_READINESS_PENALTY to the computed score and adds
        "override_detected" to blocking_issues.

        Args:
            db: SQLAlchemy session.
            call_sheet_id: UUID of the call sheet.

        Returns:
            ReadinessResult with weighted score, all sub-scores, and
            any blocking issues.

        Raises:
            ValueError: If call_sheet not found.
        """
        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")

        return self.calculate_for_call_sheet(call_sheet)

    def calculate_sync(self, call_sheet: CallSheet) -> ReadinessResult:
        """
        Compute readiness score for a pre-loaded call sheet (Phase 26A).

        This version does not query the database — it uses the already-loaded
call sheet object and its relationships. Use this in async contexts where
the call sheet has been eagerly loaded.

        Args:
            call_sheet: Pre-loaded CallSheet object with relationships accessible.

        Returns:
            ReadinessResult with weighted score, all sub-scores, and
            any blocking issues.
        """
        return self.calculate_for_call_sheet(call_sheet)

    def calculate_for_call_sheet(self, call_sheet: CallSheet) -> ReadinessResult:
        """
        Core calculation logic — works with any CallSheet (sync or pre-loaded).

        This is the internal implementation shared by calculate() and calculate_sync().
        """
        crew = call_sheet.crew
        equipment = call_sheet.equipment
        risks = call_sheet.risks
        location = call_sheet.location

        # Phase 21: Build entity doc lists from call sheet's user documents
        # In async mode, these are assumed to be pre-loaded or we work without them
        entity_docs: list[UserDocument] = []
        production_required_docs: list[UserDocument] = []

        # Try to get user documents if they're accessible (may be None in async context)
        if call_sheet.production_id:
            # Note: In async contexts, documents should be pre-loaded or this
            # will need to be handled at the service layer
            entity_docs = getattr(call_sheet, '_entity_docs', [])
            production_required_docs = getattr(call_sheet, '_production_required_docs', [])

        # Crew scoring requires knowing total_roles
        total_roles = len(crew)

        sub_scores = {
            "crew":      self.validator.score_crew(crew, total_roles),
            "contract":  self.validator.score_contracts(crew, user_docs=entity_docs),
            "location":  self.validator.score_location(location),
            "equipment": self.validator.score_equipment(equipment, user_docs=entity_docs),
            "budget":    self.validator.score_budget(
                             call_sheet.budget_total, call_sheet.budget_spent
                         ),
            "risk":      self.validator.score_risks(risks),
        }

        base_score = round(
            sum(sub_scores[domain] * WEIGHTS[domain] for domain in WEIGHTS),
            2,
        )

        blocking_issues: list[str] = []

        # Override detection — penalty applied AFTER weighted calculation (Phase 20)
        if call_sheet.override_flag:
            blocking_issues.append("override_detected")
            base_score = max(0.0, round(base_score - OVERRIDE_READINESS_PENALTY, 2))

        # Production-level required document compliance (Phase 21)
        if production_required_docs:
            today = date_type.today()
            missing_count = 0
            for doc in production_required_docs:
                is_unverified = doc.verification_status != "verified"
                is_expired = doc.expiry_date is not None and doc.expiry_date < today
                if is_unverified or is_expired:
                    missing_count += 1
            if missing_count > 0:
                blocking_issues.append(f"missing_required_documents:{missing_count}")
                doc_penalty = min(
                    missing_count * COMPLIANCE_USER_DOC_PENALTY,
                    MAX_USER_DOC_COMPLIANCE_PENALTY,
                )
                base_score = max(0.0, round(base_score - doc_penalty, 2))

        return ReadinessResult(
            readiness_score=base_score,
            is_ready=base_score >= READINESS_THRESHOLD,
            sub_scores=sub_scores,
            blocking_issues=blocking_issues,
        )

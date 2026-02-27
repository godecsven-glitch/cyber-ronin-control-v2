"""Deterministic scoring engine for all 6 readiness domains.

All formulas are sourced exclusively from core/constants.py.
No magic numbers. No AI calls. No approximations.
"""

from datetime import date as date_type
from decimal import Decimal

from core.constants import (
    BUDGET_FLOOR_SCORE,
    BUDGET_TIERS,
    COMPLIANCE_CREW_DOC_PENALTY,
    COMPLIANCE_EQUIPMENT_DOC_PENALTY,
    COMPLIANCE_EXPIRED_MULTIPLIER,
    CREW_DEPT_HEAD_WEIGHT,
    CREW_ROLE_WEIGHT,
    EQUIPMENT_CONFLICT_PENALTY,
    LOCATION_COMPLIANCE_POINTS,
    LOCATION_INSURANCE_POINTS,
    LOCATION_NO_INSURANCE_CAP,
    LOCATION_NO_PERMIT_CAP,
    LOCATION_PERMIT_POINTS,
    MAX_CREW_COMPLIANCE_PENALTY,
    MAX_EQUIPMENT_COMPLIANCE_PENALTY,
    RISK_PENALTY,
)
from database.models import CrewMember, Equipment, Location, Risk, UserDocument


class ValidationEngine:
    """
    Computes deterministic sub-scores (0–100) for each readiness domain.

    All methods are pure functions: same input → same output.
    No database access inside this class.
    """

    # ------------------------------------------------------------------ #
    # CREW COMPLETENESS                                                    #
    # crew_score = (roles_filled_pct * 0.6) + (dept_heads_pct * 0.4)     #
    # ------------------------------------------------------------------ #

    def score_crew(self, crew: list[CrewMember], total_roles: int) -> float:
        """
        Score crew completeness.

        Args:
            crew: Current crew members on the call sheet.
            total_roles: Total expected roles (denominator for roles_filled_pct).
                         If 0, returns 0 (no crew defined → not ready).

        Returns:
            float: 0.0–100.0
        """
        if total_roles == 0:
            return 0.0

        roles_filled_pct = min(len(crew) / total_roles, 1.0) * 100

        departments_with_crew = {m.department for m in crew}
        dept_heads_filled = sum(
            1 for m in crew if m.is_department_head
        )
        dept_heads_expected = len(departments_with_crew)
        dept_heads_pct = (
            (dept_heads_filled / dept_heads_expected * 100)
            if dept_heads_expected > 0
            else 0.0
        )

        score = (roles_filled_pct * CREW_ROLE_WEIGHT) + (dept_heads_pct * CREW_DEPT_HEAD_WEIGHT)
        return round(min(score, 100.0), 2)

    # ------------------------------------------------------------------ #
    # CONTRACT COVERAGE                                                    #
    # contract_score = (signed / total) * 100                             #
    # ------------------------------------------------------------------ #

    def score_contracts(
        self,
        crew: list[CrewMember],
        user_docs: list[UserDocument] | None = None,
    ) -> float:
        """
        Score contract coverage + crew certification compliance.

        Args:
            crew: Current crew members.
            user_docs: Optional list of UserDocuments for compliance checks.
                       When provided, crew members with documents_required=True
                       are penalised if no verified, non-expired document is linked.

        Returns:
            float: 0.0–100.0. Returns 100.0 if no crew (nothing to sign).
        """
        if not crew:
            return 100.0

        signed = sum(1 for m in crew if m.contract_signed)
        score = (signed / len(crew)) * 100

        # Phase 21: Certification compliance penalty
        if user_docs is not None:
            today = date_type.today()
            compliance_penalty = 0.0
            for member in crew:
                if not member.documents_required:
                    continue
                linked = [
                    d for d in user_docs
                    if d.linked_entity_type == "crew"
                    and str(d.linked_entity_id) == str(member.id)
                ]
                verified = [
                    d for d in linked
                    if d.verification_status == "verified"
                    and (d.expiry_date is None or d.expiry_date >= today)
                ]
                if not verified:
                    if linked:
                        # Doc exists but expired — half penalty
                        compliance_penalty += COMPLIANCE_CREW_DOC_PENALTY * COMPLIANCE_EXPIRED_MULTIPLIER
                    else:
                        # No doc at all
                        compliance_penalty += COMPLIANCE_CREW_DOC_PENALTY
            score = max(0.0, score - min(compliance_penalty, MAX_CREW_COMPLIANCE_PENALTY))

        return round(score, 2)

    # ------------------------------------------------------------------ #
    # LOCATION INTEGRITY                                                   #
    # Field-based: permit + insurance + compliance with hard caps          #
    # ------------------------------------------------------------------ #

    def score_location(self, location: Location | None) -> float:
        """
        Score location compliance.

        Args:
            location: Location object or None (not set → 0).

        Returns:
            float: 0.0–100.0
        """
        if location is None:
            return 0.0

        score = 0

        if location.permit_status == "approved":
            score += LOCATION_PERMIT_POINTS

        if location.insurance_verified:
            score += LOCATION_INSURANCE_POINTS

        if location.compliance_status == "compliant":
            score += LOCATION_COMPLIANCE_POINTS

        # Hard caps (applied after additive scoring)
        if location.permit_status != "approved":
            score = min(score, LOCATION_NO_PERMIT_CAP)

        if not location.insurance_verified:
            score = min(score, LOCATION_NO_INSURANCE_CAP)

        return float(score)

    # ------------------------------------------------------------------ #
    # EQUIPMENT INTEGRITY                                                  #
    # equipment_score = 100 - unassigned_pct; -40 if any conflict         #
    # ------------------------------------------------------------------ #

    def score_equipment(
        self,
        equipment: list[Equipment],
        user_docs: list[UserDocument] | None = None,
    ) -> float:
        """
        Score equipment integrity + documentation compliance.

        Args:
            equipment: Equipment items on the call sheet.
            user_docs: Optional list of UserDocuments for compliance checks.
                       When provided, equipment items with documentation_required=True
                       are penalised if no verified, non-expired document is linked.

        Returns:
            float: 0.0–100.0. Returns 100.0 if no equipment (nothing to assign).
        """
        if not equipment:
            return 100.0

        unassigned = sum(1 for e in equipment if not e.assigned)
        unassigned_pct = (unassigned / len(equipment)) * 100
        score = 100.0 - unassigned_pct

        if any(e.conflict_flag for e in equipment):
            score -= EQUIPMENT_CONFLICT_PENALTY

        # Phase 21: Documentation compliance penalty
        if user_docs is not None:
            today = date_type.today()
            compliance_penalty = 0.0
            for item in equipment:
                if not item.documentation_required:
                    continue
                linked = [
                    d for d in user_docs
                    if d.linked_entity_type == "equipment"
                    and str(d.linked_entity_id) == str(item.id)
                ]
                verified = [
                    d for d in linked
                    if d.verification_status == "verified"
                    and (d.expiry_date is None or d.expiry_date >= today)
                ]
                if not verified:
                    if linked:
                        # Doc exists but expired — half penalty
                        compliance_penalty += COMPLIANCE_EQUIPMENT_DOC_PENALTY * COMPLIANCE_EXPIRED_MULTIPLIER
                    else:
                        # No doc at all
                        compliance_penalty += COMPLIANCE_EQUIPMENT_DOC_PENALTY
            score = max(0.0, score - min(compliance_penalty, MAX_EQUIPMENT_COMPLIANCE_PENALTY))

        return round(max(0.0, score), 2)

    # ------------------------------------------------------------------ #
    # BUDGET INTEGRITY                                                     #
    # Tiered by variance %: ≤5→100, ≤10→80, ≤20→60, >20→40              #
    # ------------------------------------------------------------------ #

    def score_budget(
        self,
        budget_total: Decimal | None,
        budget_spent: Decimal | None,
    ) -> float:
        """
        Score budget integrity.

        Args:
            budget_total: Total approved budget.
            budget_spent: Amount spent to date.

        Returns:
            float: 40.0–100.0. Returns 100.0 if no budget data (not yet set).
        """
        if budget_total is None or budget_spent is None:
            return 100.0  # not yet configured, no penalty

        if budget_total == 0:
            return 100.0  # zero-budget production, nothing to track

        variance_pct = float(abs(budget_spent - budget_total) / budget_total * 100)

        for threshold, score in BUDGET_TIERS:
            if variance_pct <= threshold:
                return float(score)

        return float(BUDGET_FLOOR_SCORE)

    # ------------------------------------------------------------------ #
    # RISK SEVERITY INDEX                                                  #
    # risk_score = max(0, 100 - total_penalty)                            #
    # ------------------------------------------------------------------ #

    def score_risks(self, risks: list[Risk]) -> float:
        """
        Score risk severity.

        Args:
            risks: Risk items on the call sheet.

        Returns:
            float: 0.0–100.0. Returns 100.0 if no risks.
        """
        if not risks:
            return 100.0

        open_risks = [r for r in risks if r.status == "open"]
        total_penalty = sum(RISK_PENALTY.get(r.severity, 0) for r in open_risks)

        return float(max(0, 100 - total_penalty))

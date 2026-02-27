"""SHOGUN Production Orchestrator — Phase 24.

Single-pass, deterministic, no recursion.

Execution model:
  Phase A — Classification        (pure Python, 0 LLM calls)
  Phase B — Mandate Generation    (pure Python, 0 LLM calls)
  Phase C — Parallel Specialists  (4 LLM calls: KAITO, HANA, RYU, AKIRA)
  Phase D — Reconciliation        (pure Python, 0 LLM calls)
  Phase E — Risk Matrix           (pure Python, 0 LLM calls)
  Phase F — AIKO Communication    (1 LLM call, runs last)
  Persist — ShogunPackage DB record + Audit log event
  Commit  — single db.commit()

Total LLM calls: 5. SHOGUN itself makes 0 LLM calls.
No agent calls another agent. No loops. No retries at orchestration level.

Option B integration: shares auth + audit governance only.
Does not touch CallSheet, OrgReadinessSnapshot, or OrgAlert.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from api.models.shogun_schemas import (
    DomainOutput,
    MandatePacket,
    ProductionClassification,
    ProductionInput,
    ProductionPackage,
    SHOGUN_MODEL_VERSION,
)
from backend.agents.aiko_agent import AikoAgent
from backend.agents.akira_agent import AkiraAgent
from backend.agents.hana_agent import HanaAgent
from backend.agents.kaito_agent import KaitoAgent
from backend.agents.ryu_agent import RyuAgent
from backend.services import shogun_classifier as classifier
from backend.services import shogun_risk_builder as risk_builder
from backend.services import shogun_tension_resolver as tension_resolver
from backend.services.audit_service import log_event
from database.models import ShogunPackage

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level agent instances (shared across requests — stateless)
# ---------------------------------------------------------------------------

_kaito = KaitoAgent()
_hana = HanaAgent()
_ryu = RyuAgent()
_akira = AkiraAgent()
_aiko = AikoAgent()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def generate_production_package(
    db: Session,
    org_id: uuid.UUID,
    actor_id: uuid.UUID,
    input: ProductionInput,
) -> ProductionPackage:
    """Generate a complete production intelligence package.

    Single forward pass: classify → mandate → parallel specialists →
    reconcile → risk matrix → AIKO → persist → audit → return.

    Args:
        db: SQLAlchemy session (used for ShogunPackage insert + audit log commit).
        org_id: Organisation UUID for scoping and governance.
        actor_id: User UUID who triggered the request.
        input: User-supplied production brief.

    Returns:
        ProductionPackage with all domain outputs, risk matrix, and resolutions.
    """
    logger.info(
        "SHOGUN starting production package for org=%s project=%r",
        org_id,
        input.project_name,
    )

    # Phase A — Classification
    classification = classifier.classify(input)
    logger.debug("Classification: %s", classification.model_dump())

    # Phase B — Mandate Generation
    mandates = _build_mandates(input, classification)

    # Phase C — Parallel Specialist Execution (4 concurrent LLM calls)
    raw_results = await asyncio.gather(
        _kaito.run(mandates["TECHNICAL"]),
        _hana.run(mandates["CREATIVE"]),
        _ryu.run(mandates["LOGISTICS"]),
        _akira.run(mandates["FINANCE"]),
        return_exceptions=True,
    )
    domain_outputs = _handle_results(
        raw_results,
        domains=["TECHNICAL", "CREATIVE", "LOGISTICS", "FINANCE"],
    )

    # Phase D — Tension Reconciliation (pure Python)
    tensions = _collect_tensions(domain_outputs)
    resolutions = tension_resolver.resolve(tensions, classification)
    logger.debug("Tensions: %s resolutions: %s", len(tensions), len(resolutions))

    # Phase E — Risk Matrix (pure Python)
    risk_matrix = risk_builder.build(domain_outputs, classification, resolutions)

    # Phase F — AIKO Communication Layer (1 LLM call, runs last)
    aiko_output = await _aiko.run(
        mandates["COMMUNICATION"],
        domain_outputs,
        risk_matrix,
        resolutions,
    )

    # Build final package
    reasoning_id = uuid.uuid4()
    generated_at = datetime.now(timezone.utc)

    package = ProductionPackage(
        reasoning_id=reasoning_id,
        org_id=org_id,
        project_name=input.project_name,
        classification=classification,
        technical=domain_outputs["TECHNICAL"],
        creative=domain_outputs["CREATIVE"],
        logistics=domain_outputs["LOGISTICS"],
        finance=domain_outputs["FINANCE"],
        communication=aiko_output,
        risk_matrix=risk_matrix,
        tension_log=resolutions,
        total_tensions=len(tensions),
        model_version=SHOGUN_MODEL_VERSION,
        generated_at=generated_at,
    )

    # Persist package record (append-only)
    summary_hash = hashlib.sha256(aiko_output.summary.encode()).hexdigest()
    shogun_record = ShogunPackage(
        org_id=org_id,
        reasoning_id=reasoning_id,
        classification_json=classification.model_dump(),
        package_json=package.model_dump(mode="json"),
        model_version=SHOGUN_MODEL_VERSION,
        summary_hash=summary_hash,
        created_at=generated_at,
    )
    db.add(shogun_record)

    # Governance audit event
    margin_risk = domain_outputs["FINANCE"].validation_gates.get(
        "MARGIN_RISK_LEVEL", "UNKNOWN"
    )
    log_event(
        db,
        org_id=org_id,
        actor_id=actor_id,
        action_type="SHOGUN_PRODUCTION_PACKAGE_CREATED",
        entity_type="PRODUCTION_PACKAGE",
        entity_id=reasoning_id,
        metadata={
            "reasoning_id": str(reasoning_id),
            "project_name": input.project_name,
            "complexity": classification.complexity,
            "archetype": classification.archetype,
            "budget_pressure": classification.budget_pressure,
            "margin_risk": margin_risk,
            "tension_count": len(tensions),
            "risk_entry_count": len(risk_matrix),
            "model_version": SHOGUN_MODEL_VERSION,
        },
    )
    db.commit()

    logger.info(
        "SHOGUN package complete reasoning_id=%s tensions=%d risks=%d",
        reasoning_id,
        len(tensions),
        len(risk_matrix),
    )
    return package


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _build_mandates(
    input: ProductionInput,
    classification: ProductionClassification,
) -> dict[str, MandatePacket]:
    """Build a MandatePacket for each of the 5 specialists."""
    project_summary = (
        f"{input.project_name} — {input.production_type} production, "
        f"{input.scale} scale, {input.duration_hours}h duration, "
        f"{input.budget_currency} {input.budget:,.0f} budget, "
        f"location: {input.location}."
    )
    if input.special_requirements:
        project_summary += f" Special requirements: {input.special_requirements}"

    budget_range = (
        f"{input.budget_currency} {input.budget:,.0f} "
        f"over {input.duration_hours:.1f} hours "
        f"({classification.budget_pressure} budget pressure)"
    )

    base = dict(
        project_summary=project_summary,
        classification=classification,
        budget_range=budget_range,
        location=input.location,
        duration_hours=input.duration_hours,
    )

    return {
        "TECHNICAL": MandatePacket(
            domain="TECHNICAL",
            constraints=[
                f"Budget pressure: {classification.budget_pressure}",
                f"Complexity: {classification.complexity}",
                f"Archetype: {classification.archetype}",
            ],
            output_requirements=[
                "Camera system with specific model recommendations",
                "Audio system design",
                "Signal chain and redundancy",
                "INFRASTRUCTURE_COMPLEXITY, SINGLE_POINT_FAILURE_RISK, COMPATIBILITY_WARNINGS gates",
            ],
            **base,
        ),
        "CREATIVE": MandatePacket(
            domain="CREATIVE",
            constraints=[
                f"Archetype: {classification.archetype}",
                f"Complexity: {classification.complexity}",
                "Minimum 40 shots required",
            ],
            output_requirements=[
                "Creative concept and visual style",
                "Shot list with minimum 40 shots (A/B/C priority)",
                "Lighting approach",
                "Platform deliverable considerations",
            ],
            **base,
        ),
        "LOGISTICS": MandatePacket(
            domain="LOGISTICS",
            constraints=[
                f"Budget pressure: {classification.budget_pressure}",
                f"Complexity: {classification.complexity}",
                f"Duration: {input.duration_hours}h",
            ],
            output_requirements=[
                "Crew size and roles",
                "Hour-by-hour schedule with call times",
                "Permits required",
                "Contingency plans",
            ],
            **base,
        ),
        "FINANCE": MandatePacket(
            domain="FINANCE",
            constraints=[
                f"Currency: {input.budget_currency}",
                f"Total budget: {input.budget:,.0f}",
                f"Budget pressure: {classification.budget_pressure}",
            ],
            output_requirements=[
                "Full cost breakdown across all categories",
                "Margin risk assessment",
                "Hidden cost identification",
                "MARGIN_RISK_LEVEL, HIDDEN_COST_ALERT, COST_STRUCTURE gates",
            ],
            **base,
        ),
        "COMMUNICATION": MandatePacket(
            domain="COMMUNICATION",
            constraints=[
                "Do not change any numbers from other domain outputs",
                "Do not soften WARNING-severity risks",
                "Surface all client decision points",
            ],
            output_requirements=[
                "Executive summary (2-4 sentences)",
                "Key deliverables list",
                "Notable constraints",
                "Decision points requiring client action",
                "Post-production timeline",
            ],
            **base,
        ),
    }


def _handle_results(
    raw_results: tuple,
    domains: list[str],
) -> dict[str, DomainOutput]:
    """Map asyncio.gather results to domain outputs, degrading on exception."""
    from backend.agents.base_specialist import _degraded_output

    outputs: dict[str, DomainOutput] = {}
    for domain, result in zip(domains, raw_results):
        if isinstance(result, BaseException):
            logger.warning(
                "Agent %s raised exception: %s — using degraded output",
                domain,
                result,
            )
            outputs[domain] = _degraded_output(domain)
        else:
            outputs[domain] = result  # type: ignore[assignment]
    return outputs


def _collect_tensions(domain_outputs: dict[str, DomainOutput]) -> list[str]:
    """Collect all unique tension strings from domain outputs."""
    seen: set[str] = set()
    tensions: list[str] = []
    for output in domain_outputs.values():
        for t in output.cross_domain_tensions:
            if t not in seen:
                seen.add(t)
                tensions.append(t)
    return tensions

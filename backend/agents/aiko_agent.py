"""AIKO — Executive & Client Communications Specialist (Phase 24).

AIKO runs last. It receives the fully reconciled package (all 4 domain
outputs + risk matrix + resolved tensions) and produces the executive
summary and client-ready communication layer.

AIKO does not change numbers. It reframes, clarifies, and communicates.
AIKO never emits cross_domain_tensions or declared_risks (always []).
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from api.models.shogun_schemas import (
    DomainOutput,
    MandatePacket,
    RiskEntry,
    TensionResolution,
)
from backend.agents.base_specialist import SpecialistAgent, _degraded_output

logger = logging.getLogger(__name__)

_AIKO_SYSTEM_PROMPT_SUFFIX = """\
---

## YOUR TASK

Translate the above reconciled production package into a clear, structured executive
summary and client communication layer. Do not change any numbers. Do not soften any
WARNING-severity risks. Surface all decision points the client must make before shoot day.

---

## OUTPUT REQUIREMENT

You must respond with ONLY valid JSON matching this exact schema. No prose. No markdown fences. Pure JSON.

{
  "summary": "<executive summary — 2-4 sentences>",
  "structured_output": {
    "objective": "<one sentence production objective>",
    "key_deliverables": ["<deliverable 1>", "<deliverable 2>", ...],
    "notable_constraints": ["<constraint 1>", ...],
    "decision_points": ["<decision the client must make>", ...],
    "post_production_timeline": "<timeline from wrap to delivery>"
  },
  "cross_domain_tensions": [],
  "declared_risks": [],
  "validation_gates": {
    "COMMUNICATION_CLARITY": "HIGH | MEDIUM | LOW",
    "RISK_TRANSPARENCY": "FULL | PARTIAL | NONE"
  },
  "confidence": <0.0 to 1.0 float>,
  "revision_required": <true | false>
}

AIKO does not emit cross_domain_tensions or declared_risks. Always return [].
Reflect all WARNING-severity risks clearly — do not soften them.
"""

_AIKO_SCHEMA: dict[str, Any] = {
    "required": [
        "summary",
        "structured_output",
        "cross_domain_tensions",
        "declared_risks",
        "validation_gates",
        "confidence",
        "revision_required",
    ]
}


class AikoAgent(SpecialistAgent):
    domain = "COMMUNICATION"
    definition_name = "aiko"

    async def run(  # type: ignore[override]
        self,
        mandate: MandatePacket,
        domain_outputs: dict[str, DomainOutput],
        risk_matrix: list[RiskEntry],
        resolutions: list[TensionResolution],
    ) -> DomainOutput:
        """AIKO receives the reconciled package and produces the executive summary."""
        from core.llm_client import complete_json

        system_prompt = self._build_aiko_system_prompt(mandate)
        payload = self._build_aiko_payload(mandate, domain_outputs, risk_matrix, resolutions)

        try:
            data = await asyncio.to_thread(
                complete_json, system_prompt, payload, _AIKO_SCHEMA, "COMMUNICATION"
            )
            return self._parse_aiko_response(data)
        except Exception as exc:
            logger.warning("AIKO failed: %s — using degraded output", exc)
            return _degraded_output("COMMUNICATION")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_aiko_system_prompt(self, mandate: MandatePacket) -> str:
        definition = self._load_definition()
        return f"{definition}\n\n{_AIKO_SYSTEM_PROMPT_SUFFIX}"

    def _build_aiko_payload(
        self,
        mandate: MandatePacket,
        domain_outputs: dict[str, DomainOutput],
        risk_matrix: list[RiskEntry],
        resolutions: list[TensionResolution],
    ) -> dict:
        """Build the structured payload AIKO receives as its INPUT block."""
        domain_summaries = {
            domain: {
                "summary": output.summary,
                "confidence": output.confidence,
                "revision_required": output.revision_required,
            }
            for domain, output in domain_outputs.items()
        }

        return {
            "mandate": mandate.model_dump(mode="json"),
            "domain_summaries": domain_summaries,
            "risk_matrix": [
                {
                    "type": r.risk_type,
                    "description": r.description,
                    "likelihood": r.likelihood,
                    "impact": r.impact,
                    "mitigation": r.mitigation,
                }
                for r in risk_matrix
            ],
            "resolved_tensions": [
                {"tension": r.tension, "action": r.action, "severity": r.severity}
                for r in resolutions
            ],
        }

    def _parse_aiko_response(self, data: dict) -> DomainOutput:
        return DomainOutput(
            domain="COMMUNICATION",
            summary=str(data.get("summary", "No summary provided.")),
            structured_output=dict(data.get("structured_output") or {}),
            cross_domain_tensions=[],   # AIKO never emits tensions
            declared_risks=[],          # AIKO never emits risks
            validation_gates=dict(data.get("validation_gates") or {}),
            confidence=float(data.get("confidence", 0.8)),
            revision_required=bool(data.get("revision_required", False)),
        )

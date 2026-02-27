"""Base class for all Phase 24 specialist agents.

Architecture:
  - Each specialist runs exactly once per production request.
  - 1 LLM call per specialist via core.llm_client.complete_json.
  - Prompts built from agents/{name}/definition.md (system_prompt).
  - MandatePacket passed as structured payload — appended by complete_json.
  - LLM response validated against schema + parsed into DomainOutput.
  - On parse/validation failure: complete_json retries once internally,
    then raises. run() catches the exception and returns degraded output.
  - No retries at orchestrator level. No gateway access in subclasses.
  - async run() uses asyncio.to_thread for sync complete_json.
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any

from api.models.shogun_schemas import DeclaredRisk, DomainOutput, MandatePacket

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Output schema instruction appended to every specialist system prompt
# ---------------------------------------------------------------------------

_OUTPUT_SCHEMA = """\

---

## OUTPUT REQUIREMENT

You must respond with ONLY valid JSON matching this exact schema. No prose. No markdown fences. Pure JSON.

{
  "summary": "<1-3 sentence domain summary>",
  "structured_output": { <domain-specific structured data as key-value pairs> },
  "cross_domain_tensions": [ "<tension string>", ... ],
  "declared_risks": [
    {
      "type": "TECHNICAL|LOGISTICAL|FINANCIAL|CREATIVE",
      "description": "<specific risk description>",
      "likelihood": "LOW|MEDIUM|HIGH",
      "impact": "LOW|MEDIUM|HIGH"
    }
  ],
  "validation_gates": { <domain-specific gate fields> },
  "confidence": <0.0 to 1.0 float>,
  "revision_required": <true | false>
}

cross_domain_tensions must only contain strings from:
  CREATIVE>BUDGET, TECHNICAL>BUDGET, LOGISTICS>BUDGET,
  CREATIVE>TECHNICAL, CREATIVE>LOGISTICS,
  BUDGET>CLIENT, LOGISTICS>CLIENT, TECHNICAL>CLIENT

declared_risks must reflect genuine production risks you identified in this domain.
If no risks detected, return an empty list: []
"""

# Required fields for schema validation in complete_json
_DOMAIN_OUTPUT_SCHEMA: dict[str, Any] = {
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


# ---------------------------------------------------------------------------
# Base specialist class
# ---------------------------------------------------------------------------

class SpecialistAgent:
    """Base async specialist agent — 1 LLM call via core.llm_client."""

    domain: str = "UNKNOWN"
    definition_name: str = "unknown"

    def __init__(self) -> None:
        self._definition: str | None = None

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    async def run(self, mandate: MandatePacket) -> DomainOutput:
        """Execute the specialist: build system prompt → LLM call → DomainOutput."""
        from core.llm_client import complete_json

        system_prompt = self._build_system_prompt(mandate)
        payload = mandate.model_dump(mode="json")

        try:
            data = await asyncio.to_thread(
                complete_json,
                system_prompt,
                payload,
                self._output_schema(),
                self.domain,
            )
            return self._build_domain_output(data)
        except Exception as exc:
            logger.warning("Agent %s failed: %s — using degraded output", self.domain, exc)
            return _degraded_output(self.domain)

    # ------------------------------------------------------------------
    # Prompt building (override _domain_output_requirements in subclasses)
    # ------------------------------------------------------------------

    def _build_system_prompt(self, mandate: MandatePacket) -> str:
        """System prompt: definition + domain requirements + output schema.

        The mandate data is NOT embedded here — complete_json appends it
        as structured JSON under '## INPUT', keeping prompt concerns separated.
        """
        definition = self._load_definition()
        requirements = self._domain_output_requirements()
        return (
            f"{definition}\n\n"
            f"---\n\n"
            f"## DOMAIN-SPECIFIC OUTPUT REQUIREMENTS\n\n"
            f"{requirements}\n"
            f"{_OUTPUT_SCHEMA}"
        )

    def _domain_output_requirements(self) -> str:
        """Override in subclasses to inject domain-specific guidance."""
        return (
            "Analyse the mandate and produce a complete domain output. "
            "Populate structured_output with all relevant domain data. "
            "Identify any cross-domain tensions. "
            "Populate all required validation_gates. "
            "Declare all genuine production risks in declared_risks."
        )

    def _output_schema(self) -> dict:
        """JSON schema for required-field validation. Override to extend."""
        return _DOMAIN_OUTPUT_SCHEMA

    # ------------------------------------------------------------------
    # Response parsing
    # ------------------------------------------------------------------

    def _build_domain_output(self, data: dict) -> DomainOutput:
        """Build a validated DomainOutput from the LLM response dict."""
        raw_risks = data.get("declared_risks") or []
        declared_risks: list[DeclaredRisk] = []
        for r in raw_risks:
            try:
                if isinstance(r, dict):
                    declared_risks.append(DeclaredRisk(**r))
            except Exception:
                pass  # Skip malformed individual risk entries

        return DomainOutput(
            domain=self.domain,  # type: ignore[arg-type]
            summary=str(data.get("summary", "No summary provided.")),
            structured_output=dict(data.get("structured_output") or {}),
            cross_domain_tensions=list(data.get("cross_domain_tensions") or []),
            declared_risks=declared_risks,
            validation_gates=dict(data.get("validation_gates") or {}),
            confidence=float(data.get("confidence", 0.8)),
            revision_required=bool(data.get("revision_required", False)),
        )

    # ------------------------------------------------------------------
    # Definition file loader
    # ------------------------------------------------------------------

    def _load_definition(self) -> str:
        """Load and cache agent definition from agents/{name}/definition.md."""
        if self._definition is None:
            path = Path("agents") / self.definition_name / "definition.md"
            try:
                self._definition = path.read_text(encoding="utf-8")
            except Exception:
                self._definition = f"# {self.domain} Specialist Agent\n"
        return self._definition


# ---------------------------------------------------------------------------
# Module-level helpers (used by orchestrator and AIKO)
# ---------------------------------------------------------------------------

def _degraded_output(domain: str) -> DomainOutput:
    """Return a minimal valid DomainOutput when an agent fails entirely."""
    return DomainOutput(
        domain=domain,  # type: ignore[arg-type]
        summary=f"{domain} domain unavailable — revision required.",
        structured_output={},
        cross_domain_tensions=[],
        declared_risks=[],
        validation_gates={"error": "parse_failure"},
        confidence=0.1,
        revision_required=True,
    )

"""SHOGUN Phase D — Tension Resolver.

Pure Python. Zero LLM calls. Deterministic rule table.

Tensions are declarative flags emitted by specialist agents, e.g.:
  "CREATIVE>BUDGET"    creative ambition exceeds budget
  "TECHNICAL>BUDGET"   technical requirements exceed budget
  "LOGISTICS>BUDGET"   logistics load exceeds budget
  "CREATIVE>TECHNICAL" creative ambition exceeds technical feasibility
  "CREATIVE>LOGISTICS" creative scope impacts schedule
  "BUDGET>CLIENT"      budget risk affects client expectation
  "LOGISTICS>CLIENT"   logistics affects delivery promise
  "TECHNICAL>CLIENT"   technical constraints affect scope

SHOGUN resolves tensions using deterministic rules — no debate, no recursion.
The budget_pressure from classification determines resolution severity.
MEGA complexity overrides allow elevated technical cost.
"""

from api.models.shogun_schemas import ProductionClassification, TensionResolution

# ---------------------------------------------------------------------------
# Resolution rule table
# (tension_type, budget_pressure) → (action, severity)
# Use "*" as budget_pressure to match any value.
# ---------------------------------------------------------------------------

_RULES: dict[tuple[str, str], tuple[str, str]] = {
    # Creative over budget
    ("CREATIVE>BUDGET", "HIGH"):   ("DOWNGRADE_CREATIVE_SCOPE",  "WARNING"),
    ("CREATIVE>BUDGET", "MEDIUM"): ("FLAG_FOR_CLIENT",            "INFO"),
    ("CREATIVE>BUDGET", "LOW"):    ("ALLOW",                      "INFO"),
    # Technical over budget
    ("TECHNICAL>BUDGET", "HIGH"):   ("DOWNGRADE_TECHNICAL_SPEC",  "WARNING"),
    ("TECHNICAL>BUDGET", "MEDIUM"): ("FLAG_COST_IMPACT",          "INFO"),
    ("TECHNICAL>BUDGET", "LOW"):    ("ALLOW",                     "INFO"),
    # Logistics over budget
    ("LOGISTICS>BUDGET", "HIGH"):   ("COMPRESS_SCHEDULE",         "WARNING"),
    ("LOGISTICS>BUDGET", "MEDIUM"): ("FLAG_COST_IMPACT",          "INFO"),
    ("LOGISTICS>BUDGET", "LOW"):    ("ALLOW",                     "INFO"),
    # Creative over technical / logistics
    ("CREATIVE>TECHNICAL", "*"):   ("FLAG_TECHNICAL_CONSTRAINT",  "INFO"),
    ("CREATIVE>LOGISTICS", "*"):   ("FLAG_SCHEDULE_IMPACT",       "INFO"),
    # Client-facing tensions
    ("BUDGET>CLIENT",    "*"):     ("ESCALATE_TO_CLIENT",         "WARNING"),
    ("LOGISTICS>CLIENT", "*"):     ("FLAG_DELIVERY_RISK",         "INFO"),
    ("TECHNICAL>CLIENT", "*"):     ("EXPLAIN_CONSTRAINT",         "INFO"),
}

# MEGA complexity special override: technical over budget is allowed (elevated risk)
_MEGA_OVERRIDES: dict[str, tuple[str, str]] = {
    "TECHNICAL>BUDGET": ("ALLOW_OVERRIDE", "WARNING"),
}

# Human-readable reason strings per action
_ACTION_REASONS: dict[str, str] = {
    "DOWNGRADE_CREATIVE_SCOPE":  "High budget pressure — creative scope reduced to fit budget",
    "FLAG_FOR_CLIENT":           "Medium budget pressure — creative ambition flagged for client decision",
    "ALLOW":                     "Budget pressure is low — no action required",
    "DOWNGRADE_TECHNICAL_SPEC":  "High budget pressure — technical spec downgraded to standard tier",
    "FLAG_COST_IMPACT":          "Cost impact identified — flagged for client awareness",
    "COMPRESS_SCHEDULE":         "High budget pressure — schedule compressed to reduce crew day rates",
    "FLAG_TECHNICAL_CONSTRAINT": "Creative ambition may exceed technical feasibility — flagged for KAITO review",
    "FLAG_SCHEDULE_IMPACT":      "Creative scope may impact schedule density — flagged for RYU review",
    "ESCALATE_TO_CLIENT":        "Budget risk affects client deliverables — client decision required",
    "FLAG_DELIVERY_RISK":        "Logistics load may impact delivery timeline — flagged for client",
    "EXPLAIN_CONSTRAINT":        "Technical constraints affect scope — explanation prepared for client",
    "ALLOW_OVERRIDE":            "MEGA complexity — elevated technical cost approved with elevated risk flag",
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def resolve(
    tensions: list[str],
    classification: ProductionClassification,
) -> list[TensionResolution]:
    """Resolve a list of cross-domain tension strings deterministically.

    Args:
        tensions: List of tension strings from specialist agents.
        classification: Production classification (complexity, budget_pressure).

    Returns:
        List of TensionResolution objects. Unknown tensions are silently ignored.
    """
    resolutions: list[TensionResolution] = []
    seen: set[str] = set()

    for tension in tensions:
        # Deduplicate — same tension from multiple agents resolved once
        if tension in seen:
            continue
        seen.add(tension)

        resolution = _resolve_one(tension, classification)
        if resolution is not None:
            resolutions.append(resolution)

    return resolutions


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _resolve_one(
    tension: str,
    classification: ProductionClassification,
) -> TensionResolution | None:
    """Resolve a single tension string. Returns None for unknown tensions."""
    # MEGA complexity override takes precedence for certain tensions
    if classification.complexity == "MEGA" and tension in _MEGA_OVERRIDES:
        action, severity = _MEGA_OVERRIDES[tension]
        return TensionResolution(
            tension=tension,
            action=action,
            reason=_ACTION_REASONS.get(action, action),
            severity=severity,  # type: ignore[arg-type]
        )

    # Try budget-pressure-specific rule first
    key = (tension, classification.budget_pressure)
    if key in _RULES:
        action, severity = _RULES[key]
        return TensionResolution(
            tension=tension,
            action=action,
            reason=_ACTION_REASONS.get(action, action),
            severity=severity,  # type: ignore[arg-type]
        )

    # Fall back to wildcard rule ("*")
    wildcard_key = (tension, "*")
    if wildcard_key in _RULES:
        action, severity = _RULES[wildcard_key]
        return TensionResolution(
            tension=tension,
            action=action,
            reason=_ACTION_REASONS.get(action, action),
            severity=severity,  # type: ignore[arg-type]
        )

    # Unknown tension — ignore safely (no crash)
    return None

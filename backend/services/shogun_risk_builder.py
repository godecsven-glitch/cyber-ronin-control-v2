"""SHOGUN Phase E — Risk Matrix Builder.

Pure Python. Zero LLM calls. Aggregates risk entries from multiple sources.

Risk sources (in order of precedence):
  1. Agent declared_risks — explicit risks reported by each specialist
  2. KAITO validation_gates["SINGLE_POINT_FAILURE_RISK"] == "YES"  → HIGH TECHNICAL risk
  3. AKIRA validation_gates["MARGIN_RISK_LEVEL"] == "HIGH"         → HIGH FINANCIAL risk
  4. AKIRA validation_gates["MARGIN_RISK_LEVEL"] == "MEDIUM"       → MEDIUM FINANCIAL risk
  5. AKIRA validation_gates["HIDDEN_COST_ALERT"] present           → MEDIUM FINANCIAL risk entry
  6. RYU structured_output["schedule_density"] == "HIGH"           → MEDIUM LOGISTICAL risk
  7. complexity == MEGA                                             → standing TECHNICAL + LOGISTICAL entries
  8. complexity == COMPLEX                                          → standing LOGISTICAL entry
  9. TensionResolution severity == "WARNING"                        → domain-mapped risk entry

All entries are deduplicated by description and sorted by impact (HIGH first).
"""

from api.models.shogun_schemas import (
    DomainOutput,
    ProductionClassification,
    RiskEntry,
    TensionResolution,
)

# Default mitigations for agent-declared risks by type + likelihood
_DECLARED_RISK_MITIGATIONS: dict[str, dict[str, str]] = {
    "TECHNICAL": {
        "HIGH":   "Assign dedicated technical lead. Deploy backup systems before shoot day.",
        "MEDIUM": "Pre-shoot equipment test required. Document contingency procedure.",
        "LOW":    "Monitor and document. No immediate action required.",
    },
    "LOGISTICAL": {
        "HIGH":   "Immediate escalation to production manager. Contingency plan required.",
        "MEDIUM": "Flag in production meeting. Contingency documented.",
        "LOW":    "Monitor. Include in daily production report.",
    },
    "FINANCIAL": {
        "HIGH":   "Immediate budget review required. Client sign-off before committing costs.",
        "MEDIUM": "Flag in budget tracker. Reserve contingency allocation.",
        "LOW":    "Note in financial report. Review at wrap.",
    },
    "CREATIVE": {
        "HIGH":   "Creative brief review required. Director and producer alignment needed.",
        "MEDIUM": "Flag in pre-production meeting. Alternative approach documented.",
        "LOW":    "Monitor on shoot day. Capture A-tier shots first.",
    },
}

# ---------------------------------------------------------------------------
# Mitigation library
# ---------------------------------------------------------------------------

_MITIGATIONS = {
    "single_point_failure": (
        "Deploy backup systems for all critical signal paths. "
        "Minimum dual-path recording on all primary cameras."
    ),
    "margin_high": (
        "Immediate scope review required. "
        "Identify 3 cost reduction options before shoot day."
    ),
    "margin_medium": (
        "Monitor daily against budget tracker. "
        "10% contingency buffer to be held in reserve."
    ),
    "hidden_costs": (
        "Review AKIRA cost breakdown for flagged hidden cost centers. "
        "Validate before finalising production budget."
    ),
    "schedule_density": (
        "Build 20% buffer into all shot windows. "
        "Prioritise A-tier shots first; cut C-tier if running behind."
    ),
    "mega_technical": (
        "Dedicated technical director on-site. "
        "Full equipment rehearsal 48h before go-live."
    ),
    "mega_logistical": (
        "Logistics coordinator on-site from Day -2. "
        "Contingency transport and accommodation pre-booked."
    ),
    "complex_logistical": (
        "First AD responsible for schedule integrity. "
        "Contingency plan documented for top 3 risk scenarios."
    ),
    "creative_budget_warning": (
        "Creative scope has been flagged for reduction. "
        "Confirm adjusted shot list with director before shoot."
    ),
    "technical_budget_warning": (
        "Technical specification may require downgrade. "
        "Confirm equipment tier with KAITO before finalising rental."
    ),
    "logistics_budget_warning": (
        "Schedule compression applied. "
        "Confirm adjusted crew day rates with production manager."
    ),
    "budget_client_warning": (
        "Budget risk escalated to client. "
        "Written sign-off required before committing to production."
    ),
    "default_warning": (
        "Risk flagged by reconciliation engine. Review before shoot day."
    ),
}

# Tension → (risk_type, description, likelihood, impact)
_TENSION_RISK_MAP: dict[str, tuple[str, str, str, str]] = {
    "CREATIVE>BUDGET":   ("FINANCIAL",    "Creative scope may exceed budget allocation",   "MEDIUM", "HIGH"),
    "TECHNICAL>BUDGET":  ("FINANCIAL",    "Technical requirements may exceed budget",       "MEDIUM", "HIGH"),
    "LOGISTICS>BUDGET":  ("FINANCIAL",    "Logistics load may exceed budget allocation",    "MEDIUM", "MEDIUM"),
    "BUDGET>CLIENT":     ("FINANCIAL",    "Budget risk visible to client",                  "HIGH",   "HIGH"),
    "LOGISTICS>CLIENT":  ("LOGISTICAL",   "Delivery timeline may not meet client expectation", "MEDIUM", "HIGH"),
    "TECHNICAL>CLIENT":  ("TECHNICAL",    "Technical constraints may limit deliverable scope", "LOW",  "MEDIUM"),
    "CREATIVE>TECHNICAL":("TECHNICAL",    "Creative ambition may exceed technical feasibility", "LOW", "MEDIUM"),
    "CREATIVE>LOGISTICS":("LOGISTICAL",   "Creative scope may impact schedule density",     "LOW",    "MEDIUM"),
}

_TENSION_MITIGATION_MAP: dict[str, str] = {
    "CREATIVE>BUDGET":    _MITIGATIONS["creative_budget_warning"],
    "TECHNICAL>BUDGET":   _MITIGATIONS["technical_budget_warning"],
    "LOGISTICS>BUDGET":   _MITIGATIONS["logistics_budget_warning"],
    "BUDGET>CLIENT":      _MITIGATIONS["budget_client_warning"],
    "LOGISTICS>CLIENT":   _MITIGATIONS["default_warning"],
    "TECHNICAL>CLIENT":   _MITIGATIONS["default_warning"],
    "CREATIVE>TECHNICAL": _MITIGATIONS["default_warning"],
    "CREATIVE>LOGISTICS": _MITIGATIONS["default_warning"],
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build(
    domain_outputs: dict[str, DomainOutput],
    classification: ProductionClassification,
    resolutions: list[TensionResolution],
) -> list[RiskEntry]:
    """Build the production risk matrix deterministically.

    Args:
        domain_outputs: Dict keyed by domain name → DomainOutput.
        classification: Production classification.
        resolutions: Resolved tensions from Phase D.

    Returns:
        List of RiskEntry objects, deduplicated and ordered by impact.
    """
    entries: list[RiskEntry] = []
    seen_descriptions: set[str] = set()

    def _add(entry: RiskEntry) -> None:
        if entry.description not in seen_descriptions:
            seen_descriptions.add(entry.description)
            entries.append(entry)

    # --- Source 1: Agent-declared risks (primary source — trust the specialists) ---
    for output in domain_outputs.values():
        for dr in output.declared_risks:
            mitigation = (
                _DECLARED_RISK_MITIGATIONS
                .get(dr.type, {})
                .get(dr.likelihood, "Review and document before shoot day.")
            )
            _add(RiskEntry(
                risk_type=dr.type,  # type: ignore[arg-type]
                description=dr.description,
                likelihood=dr.likelihood,  # type: ignore[arg-type]
                impact=dr.impact,  # type: ignore[arg-type]
                mitigation=mitigation,
            ))

    # --- Source 2: KAITO — single point of failure ---
    kaito = domain_outputs.get("TECHNICAL")
    if kaito:
        spf = kaito.validation_gates.get("SINGLE_POINT_FAILURE_RISK", "NO")
        if str(spf).upper() == "YES":
            _add(RiskEntry(
                risk_type="TECHNICAL",
                description="Single point of failure identified in technical infrastructure",
                likelihood="HIGH",
                impact="HIGH",
                mitigation=_MITIGATIONS["single_point_failure"],
            ))

    # --- Source 3-5: AKIRA validation_gates ---
    akira = domain_outputs.get("FINANCE")
    if akira:
        margin = str(akira.validation_gates.get("MARGIN_RISK_LEVEL", "")).upper()
        if margin == "HIGH":
            _add(RiskEntry(
                risk_type="FINANCIAL",
                description="Production margin at high risk — budget may be insufficient",
                likelihood="HIGH",
                impact="HIGH",
                mitigation=_MITIGATIONS["margin_high"],
            ))
        elif margin == "MEDIUM":
            _add(RiskEntry(
                risk_type="FINANCIAL",
                description="Production margin at medium risk — contingency buffer required",
                likelihood="MEDIUM",
                impact="MEDIUM",
                mitigation=_MITIGATIONS["margin_medium"],
            ))

        hidden = akira.validation_gates.get("HIDDEN_COST_ALERT")
        if hidden and str(hidden).upper() not in ("NONE", "", "FALSE"):
            _add(RiskEntry(
                risk_type="FINANCIAL",
                description="Hidden cost centers identified in budget analysis",
                likelihood="MEDIUM",
                impact="MEDIUM",
                mitigation=_MITIGATIONS["hidden_costs"],
            ))

    # --- Source 6: RYU schedule density ---
    ryu = domain_outputs.get("LOGISTICS")
    if ryu:
        density = str(ryu.structured_output.get("schedule_density", "")).upper()
        if density == "HIGH":
            _add(RiskEntry(
                risk_type="LOGISTICAL",
                description="High schedule density — limited buffer for delays",
                likelihood="MEDIUM",
                impact="MEDIUM",
                mitigation=_MITIGATIONS["schedule_density"],
            ))

    # --- Source 7-8: Complexity-based standing risks ---
    if classification.complexity == "MEGA":
        _add(RiskEntry(
            risk_type="TECHNICAL",
            description="MEGA scale — elevated infrastructure complexity across all systems",
            likelihood="MEDIUM",
            impact="HIGH",
            mitigation=_MITIGATIONS["mega_technical"],
        ))
        _add(RiskEntry(
            risk_type="LOGISTICAL",
            description="MEGA scale — elevated coordination complexity across all departments",
            likelihood="MEDIUM",
            impact="HIGH",
            mitigation=_MITIGATIONS["mega_logistical"],
        ))
    elif classification.complexity == "COMPLEX":
        _add(RiskEntry(
            risk_type="LOGISTICAL",
            description="Complex production — multi-department coordination required",
            likelihood="LOW",
            impact="MEDIUM",
            mitigation=_MITIGATIONS["complex_logistical"],
        ))

    # --- Source 9: Warning-severity resolutions ---
    for resolution in resolutions:
        if resolution.severity == "WARNING":
            tension_risk = _TENSION_RISK_MAP.get(resolution.tension)
            if tension_risk:
                risk_type, description, likelihood, impact = tension_risk
                mitigation = _TENSION_MITIGATION_MAP.get(
                    resolution.tension, _MITIGATIONS["default_warning"]
                )
                _add(RiskEntry(
                    risk_type=risk_type,  # type: ignore[arg-type]
                    description=description,
                    likelihood=likelihood,  # type: ignore[arg-type]
                    impact=impact,  # type: ignore[arg-type]
                    mitigation=mitigation,
                ))

    # Sort: HIGH impact first, then MEDIUM, then LOW
    _impact_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    entries.sort(key=lambda e: _impact_order.get(e.impact, 3))

    return entries

"""AKIRA — Budget & Margin Control Specialist (Phase 24)."""

from backend.agents.base_specialist import SpecialistAgent


class AkiraAgent(SpecialistAgent):
    domain = "FINANCE"
    definition_name = "akira"

    def _domain_output_requirements(self) -> str:
        return """\
Analyse the full budget structure and margin risk for this production.

Your structured_output must include:
  "total_estimated_cost": <float in the production currency>,
  "budget_allocated": <float — from mandate>,
  "variance": <float — positive means over budget>,
  "cost_breakdown": {
    "above_the_line": <float>,
    "crew_labor": <float>,
    "equipment_rental": <float>,
    "locations_permits": <float>,
    "catering_transport": <float>,
    "post_production": <float>,
    "contingency_10pct": <float>
  },
  "currency": "<currency code>",
  "cost_per_shoot_day": <float>

Your validation_gates must include:
  "MARGIN_RISK_LEVEL": "LOW | MEDIUM | HIGH",
  "HIDDEN_COST_ALERT": "<description of overlooked cost areas, or NONE>",
  "COST_STRUCTURE": "<summary of major cost categories and proportional allocation>"

Flag CREATIVE>BUDGET if creative scope drives costs above budget.
Flag TECHNICAL>BUDGET if technical requirements drive costs above budget.
Flag LOGISTICS>BUDGET if crew size or schedule length drives costs above budget.
Flag BUDGET>CLIENT if the budget variance requires client decision.

In declared_risks, list all FINANCIAL risks: cost overrun likelihood, undisclosed
vendor fees, currency exposure, contingency adequacy, hidden cost categories.
Each risk must have a specific description.
"""

"""RYU — Logistics Coordinator (Phase 24)."""

from backend.agents.base_specialist import SpecialistAgent


class RyuAgent(SpecialistAgent):
    domain = "LOGISTICS"
    definition_name = "ryu"

    def _domain_output_requirements(self) -> str:
        return """\
Design the full logistics plan for this production.

Your structured_output must include:
  "crew_size": <integer>,
  "crew_roles": ["<role 1>", "<role 2>", ...],
  "general_crew_call": "<HH:MM>",
  "first_shot_time": "<HH:MM>",
  "wrap_time": "<HH:MM>",
  "schedule_density": "LOW | MEDIUM | HIGH",
  "schedule_blocks": [
    {"time": "<HH:MM>", "activity": "<description>"}
    ... (hour-by-hour, minimum 4 blocks)
  ],
  "permits_required": ["<permit 1>", ...],
  "catering": "<breakfast/lunch/craft services plan>",
  "contingencies": ["<contingency 1>", ...]

schedule_density must reflect: LOW (comfortable pacing), MEDIUM (tight but achievable),
HIGH (very tight — back-to-back shots with minimal buffer).

Your validation_gates must include:
  "UNION_COMPLIANCE": "YES | NO | N/A",
  "MEAL_BREAK_COMPLIANCE": "YES | NO",
  "PERMIT_LEAD_TIME_ADEQUATE": "YES | NO | UNKNOWN"

Flag LOGISTICS>BUDGET if crew size or day count exceeds budget pressure.
Flag LOGISTICS>CLIENT if schedule constraints affect delivery timeline.
Flag CREATIVE>LOGISTICS in your output only if pre-existing tension exists from mandate.

In declared_risks, list all LOGISTICAL risks: permit uncertainties, crew availability,
weather contingencies, location access issues, equipment transport delays, etc.
Each risk must have a specific description.
"""

"""KAITO — Technical Infrastructure Specialist (Phase 24)."""

from backend.agents.base_specialist import SpecialistAgent


class KaitoAgent(SpecialistAgent):
    domain = "TECHNICAL"
    definition_name = "kaito"

    def _domain_output_requirements(self) -> str:
        return """\
Analyse the technical infrastructure requirements for this production.

Your structured_output must include:
  "camera_system": "<primary camera recommendation with model>",
  "audio_system": "<wireless/boom setup recommendation>",
  "lighting_package": "<lighting approach and key equipment>",
  "signal_chain": "<camera-to-output signal path description>",
  "power_strategy": "<power sources and backup plan>",
  "redundancy_design": "<backup systems for critical paths>",
  "schedule_density": "LOW | MEDIUM | HIGH"

Your validation_gates must include:
  "INFRASTRUCTURE_COMPLEXITY": "LOW | MODERATE | HIGH",
  "SINGLE_POINT_FAILURE_RISK": "YES | NO",
  "COMPATIBILITY_WARNINGS": "<list issues or NONE>"

If SINGLE_POINT_FAILURE_RISK is YES, describe the failure point in COMPATIBILITY_WARNINGS.
Flag CREATIVE>TECHNICAL if creative ambition exceeds infrastructure feasibility.
Flag TECHNICAL>BUDGET if required infrastructure exceeds budget tier.
Flag TECHNICAL>CLIENT if technical constraints affect promised deliverables.

In declared_risks, list all TECHNICAL risks you identify: signal failures, equipment
compatibility issues, power risks, weather/environmental exposure risks, etc.
Each risk must have a specific description, not a generic category label.
"""

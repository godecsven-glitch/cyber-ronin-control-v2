"""HANA — Creative Structure Specialist (Phase 24)."""

from backend.agents.base_specialist import SpecialistAgent


class HanaAgent(SpecialistAgent):
    domain = "CREATIVE"
    definition_name = "hana"

    def _domain_output_requirements(self) -> str:
        return """\
Design the creative structure and shot architecture for this production.

Your structured_output must include:
  "concept": "<2-3 sentence creative concept>",
  "visual_style": "<visual language and aesthetic direction>",
  "shot_count": <integer — minimum 40>,
  "shot_priorities": {
    "A_tier": <count — must-capture shots>,
    "B_tier": <count — important shots>,
    "C_tier": <count — bonus shots>
  },
  "key_shots": [
    {"shot_id": "001", "description": "<shot>", "priority": "A|B|C", "movement": "<static|handheld|gimbal|drone>"}
    ... (minimum 5 representative shots)
  ],
  "lighting_approach": "<natural|practical|artificial|mixed>",
  "platform_considerations": "<main deliverable format + social media variants>"

Your validation_gates must include:
  "MINIMUM_SHOT_COUNT_MET": true | false,
  "NARRATIVE_COHERENCE": "LOW | MEDIUM | HIGH"

Flag CREATIVE>BUDGET if the shot list requires resources beyond budget tier.
Flag CREATIVE>TECHNICAL if shots require equipment/infrastructure not in the mandate.
Flag CREATIVE>LOGISTICS if shot count or complexity challenges the schedule.

In declared_risks, list all CREATIVE risks: ambitious shots with low feasibility,
lighting requirements that conflict with schedule, or content complexity risks.
Each risk must have a specific description.
"""

"""Base agent execution class."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, TYPE_CHECKING

from backend.integrations.response_parser import ResponseParser
from core.exceptions import AgentExecutionError
from core.gate_validator import GateValidator

if TYPE_CHECKING:
    from backend.services.ai_gateway import AIGateway, AIRequest


@dataclass
class AgentIdentity:
    """Agent identity loaded from definition file."""

    name: str
    definition: str
    definition_path: Path


class BaseAgent:
    """
    Base execution spine for all specialist agents.

    Responsibilities:
    - Load agent definition from filesystem
    - Build structured prompts
    - Execute via LLM
    - Parse and validate responses
    - Enforce schema compliance
    """

    def __init__(
        self,
        agent_name: str,
        agents_dir: Path = Path("agents"),
    ):
        # Lazy import to avoid circular dependency
        from backend.services.ai_gateway import AIGateway

        self.agent_name = agent_name
        self.agents_dir = agents_dir
        self.identity = self._load_identity()
        self.ai_gateway = AIGateway()
        self.gate_validator = GateValidator()

    def _load_identity(self) -> AgentIdentity:
        """Load agent definition from filesystem."""
        definition_path = self.agents_dir / self.agent_name / "definition.md"

        if not definition_path.exists():
            raise AgentExecutionError(
                f"Agent definition not found: {definition_path}",
                agent_name=self.agent_name,
            )

        try:
            definition = definition_path.read_text(encoding="utf-8")
        except Exception as e:
            raise AgentExecutionError(
                f"Failed to read agent definition: {e}",
                agent_name=self.agent_name,
            ) from e

        if not definition.strip():
            raise AgentExecutionError(
                "Agent definition is empty",
                agent_name=self.agent_name,
            )

        return AgentIdentity(
            name=self.agent_name,
            definition=definition,
            definition_path=definition_path,
        )

    def build_prompt(self, dispatch_payload: dict[str, Any]) -> str:
        """
        Construct structured prompt from agent definition and dispatch payload.

        Injects:
        - Agent definition (identity, boundaries, standards)
        - Dispatch payload (mission context, inputs, constraints)
        - Explicit instruction to follow RESPONSE SCHEMA 1.0
        """
        mission_id = dispatch_payload.get("MISSION_ID", "UNKNOWN")
        mission_context = dispatch_payload.get("MISSION_CONTEXT", "")
        domain_objective = dispatch_payload.get("DOMAIN_OBJECTIVE", "")
        inputs = dispatch_payload.get("INPUTS", {})
        constraints = dispatch_payload.get("CONSTRAINTS", {})

        prompt = f"""# AGENT DEFINITION

{self.identity.definition}

---

# DISPATCH PAYLOAD

MISSION_ID: {mission_id}

MISSION_CONTEXT:
{mission_context}

DOMAIN_OBJECTIVE:
{domain_objective}

INPUTS:
{self._format_dict(inputs)}

CONSTRAINTS:
{self._format_dict(constraints)}

---

# CRITICAL INSTRUCTION

You MUST respond using RESPONSE SCHEMA 1.0 structure.

Required fields:
- MISSION_ID: {mission_id}
- AGENT_NAME: {self.agent_name.upper()}
- DOMAIN_SCOPE_CONFIRMATION: (restate task in one sentence)
- PRIMARY_OUTPUT: (structured deliverable, bullet or section format)
- ASSUMPTIONS: (explicit assumptions made, or NONE)
- CONSTRAINTS_DETECTED: (domain-specific constraints discovered, or NONE)
- RISK_FLAGS: (RED / YELLOW / GREEN with description)
- CROSS_DOMAIN_TENSION: (conflicts with Budget/Logistics/Technical/Creative, or NONE)
- REVISION_REQUIRED: (YES / NO, with explanation if YES)
- CONFIDENCE_SCORE: (0.0 - 1.0)

No narrative framing.
No executive summary.
Structured output only.

Respond now.
"""

        return prompt

    def execute(self, dispatch_payload: dict[str, Any]) -> dict[str, Any]:
        """
        Execute agent with dispatch payload.

        Returns validated structured response conforming to RESPONSE SCHEMA 1.0.
        Raises AgentExecutionError if execution fails.
        Raises SchemaValidationError if response structure is malformed.
        Raises GateViolationError if response violates domain-specific rules.
        """
        # Lazy import to avoid circular dependency
        from backend.services.ai_gateway import AIRequest

        mission_id = dispatch_payload.get("MISSION_ID", "UNKNOWN")

        try:
            prompt = self.build_prompt(dispatch_payload)

            # Build AI Gateway request with cost controls
            ai_request = AIRequest(
                agent=self.agent_name.upper(),
                task_type=dispatch_payload.get("TASK_TYPE", "analysis"),
                input_data={"prompt": prompt},
                complexity=dispatch_payload.get("COMPLEXITY", "normal"),
                escalation_level=dispatch_payload.get("ESCALATION_LEVEL", 0),
                temperature=0.3,
            )

            # Execute through AI Gateway (routing + caching + cost tracking)
            ai_response = self.ai_gateway.generate(ai_request)
            raw_response = ai_response.content

            # Structural validation
            validated_response = ResponseParser.parse(raw_response)

            # Domain enforcement layer
            self.gate_validator.validate(validated_response)

            return validated_response

        except Exception as e:
            if not isinstance(e, AgentExecutionError):
                raise AgentExecutionError(
                    f"Agent execution failed: {str(e)}",
                    agent_name=self.agent_name,
                    mission_id=mission_id,
                ) from e
            raise

    @staticmethod
    def _format_dict(data: dict[str, Any]) -> str:
        """Format dictionary for prompt injection."""
        if not data:
            return "NONE"

        lines = []
        for key, value in data.items():
            lines.append(f"* {key}: {value}")

        return "\n".join(lines)

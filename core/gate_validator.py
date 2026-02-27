"""Domain-specific validation gate enforcement."""

from typing import Any, Callable

from core.exceptions import GateViolationError


class GateValidator:
    """
    Enforces agent-specific semantic validation rules per system/inter_agent_schema.md.

    Validates:
    - Required field presence (per agent)
    - Enum value correctness (strict, case-sensitive)

    Does NOT validate:
    - Semantic correctness of text fields
    - Business logic
    - Cross-agent dependencies
    """

    def __init__(self):
        self._validators: dict[str, Callable[[dict[str, Any]], None]] = {
            "AKIRA": self._validate_akira,
            "RYU": self._validate_ryu,
            "KAITO": self._validate_kaito,
            "SHOGUN": self._validate_shogun,
            "HANA": self._validate_hana,
            "AIKO": self._validate_aiko,
        }

    def validate(self, response: dict[str, Any]) -> None:
        """
        Validate agent response against domain-specific rules.

        Raises GateViolationError if validation fails.
        """
        agent_name = response.get("AGENT_NAME", "UNKNOWN")
        mission_id = response.get("MISSION_ID", "UNKNOWN")

        if agent_name not in self._validators:
            raise GateViolationError(
                agent_name=agent_name,
                mission_id=mission_id,
                violations=[f"No gate validator registered for agent '{agent_name}'"],
            )

        self._validators[agent_name](response)

    def _validate_akira(self, response: dict[str, Any]) -> None:
        """Validate AKIRA (Budget Gate) required fields per schema."""
        violations = []
        agent_name = response["AGENT_NAME"]
        mission_id = response["MISSION_ID"]

        if "COST_STRUCTURE" not in response:
            violations.append("Missing required field: COST_STRUCTURE")

        if "MARGIN_RISK_LEVEL" not in response:
            violations.append("Missing required field: MARGIN_RISK_LEVEL")
        elif response["MARGIN_RISK_LEVEL"] not in ("LOW", "MEDIUM", "HIGH"):
            violations.append(
                f"Invalid MARGIN_RISK_LEVEL: '{response['MARGIN_RISK_LEVEL']}' "
                "(must be LOW, MEDIUM, or HIGH)"
            )

        if "HIDDEN_COST_ALERT" not in response:
            violations.append("Missing required field: HIDDEN_COST_ALERT")

        if violations:
            raise GateViolationError(
                agent_name=agent_name,
                mission_id=mission_id,
                violations=violations,
            )

    def _validate_ryu(self, response: dict[str, Any]) -> None:
        """Validate RYU (Logistics Gate) required fields per schema."""
        violations = []
        agent_name = response["AGENT_NAME"]
        mission_id = response["MISSION_ID"]

        if "SCHEDULE_FEASIBILITY" not in response:
            violations.append("Missing required field: SCHEDULE_FEASIBILITY")
        elif response["SCHEDULE_FEASIBILITY"] not in (
            "FEASIBLE",
            "COMPRESSED",
            "UNREALISTIC",
        ):
            violations.append(
                f"Invalid SCHEDULE_FEASIBILITY: '{response['SCHEDULE_FEASIBILITY']}' "
                "(must be FEASIBLE, COMPRESSED, or UNREALISTIC)"
            )

        if "CREW_LOAD_STATUS" not in response:
            violations.append("Missing required field: CREW_LOAD_STATUS")
        elif response["CREW_LOAD_STATUS"] not in ("OPTIMAL", "STRETCHED", "OVERLOADED"):
            violations.append(
                f"Invalid CREW_LOAD_STATUS: '{response['CREW_LOAD_STATUS']}' "
                "(must be OPTIMAL, STRETCHED, or OVERLOADED)"
            )

        if "DEPENDENCY_COLLISIONS" not in response:
            violations.append("Missing required field: DEPENDENCY_COLLISIONS")

        if violations:
            raise GateViolationError(
                agent_name=agent_name,
                mission_id=mission_id,
                violations=violations,
            )

    def _validate_kaito(self, response: dict[str, Any]) -> None:
        """Validate KAITO (Technical Gate) required fields per schema."""
        violations = []
        agent_name = response["AGENT_NAME"]
        mission_id = response["MISSION_ID"]

        if "INFRASTRUCTURE_COMPLEXITY" not in response:
            violations.append("Missing required field: INFRASTRUCTURE_COMPLEXITY")
        elif response["INFRASTRUCTURE_COMPLEXITY"] not in ("LOW", "MODERATE", "HIGH"):
            violations.append(
                f"Invalid INFRASTRUCTURE_COMPLEXITY: '{response['INFRASTRUCTURE_COMPLEXITY']}' "
                "(must be LOW, MODERATE, or HIGH)"
            )

        if "SINGLE_POINT_FAILURE_RISK" not in response:
            violations.append("Missing required field: SINGLE_POINT_FAILURE_RISK")
        elif response["SINGLE_POINT_FAILURE_RISK"] not in ("YES", "NO"):
            violations.append(
                f"Invalid SINGLE_POINT_FAILURE_RISK: '{response['SINGLE_POINT_FAILURE_RISK']}' "
                "(must be YES or NO)"
            )

        if "COMPATIBILITY_WARNINGS" not in response:
            violations.append("Missing required field: COMPATIBILITY_WARNINGS")

        if violations:
            raise GateViolationError(
                agent_name=agent_name,
                mission_id=mission_id,
                violations=violations,
            )

    def _validate_shogun(self, response: dict[str, Any]) -> None:
        """SHOGUN has no additional gate requirements beyond base schema."""
        pass

    def _validate_hana(self, response: dict[str, Any]) -> None:
        """HANA has no additional gate requirements beyond base schema."""
        pass

    def _validate_aiko(self, response: dict[str, Any]) -> None:
        """AIKO has no additional gate requirements beyond base schema."""
        pass

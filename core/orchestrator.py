"""SHOGUN orchestrator - mission coordination brain."""

from typing import Any

from core.agent_base import BaseAgent
from core.exceptions import (
    AgentExecutionError,
    GateViolationError,
    LLMTransportError,
    SchemaValidationError,
)


class ShogunOrchestrator:
    """
    Mission coordinator for specialist agent execution.

    Responsibilities:
    - Accept mission requests
    - Activate specialists in deterministic order
    - Handle execution failures cleanly
    - Detect cross-domain tension markers
    - Produce unified mission reports

    MVP Scope (Phase 3.3):
    - Sequential execution only (AKIRA → RYU → KAITO)
    - No parallel execution
    - No retry logic at orchestration level
    - No conflict resolution
    - Detection and aggregation only
    """

    EXECUTION_ORDER = ["AKIRA", "RYU", "KAITO"]

    def __init__(self):
        """Initialize SHOGUN with specialist agents."""
        self.agents: dict[str, BaseAgent] = {
            "AKIRA": BaseAgent("akira"),
            "RYU": BaseAgent("ryu"),
            "KAITO": BaseAgent("kaito"),
        }

    def execute_mission(self, mission_payload: dict[str, Any]) -> dict[str, Any]:
        """
        Execute mission by coordinating specialist agents.

        Args:
            mission_payload: Mission request containing:
                - MISSION_ID: Unique mission identifier
                - OBJECTIVE: High-level mission goal
                - CONTEXT: Situational context
                - CONSTRAINTS: Known constraints

        Returns:
            Structured mission report with agent results or failure details.

        Failure handling:
        - Any agent failure stops execution
        - Returns explicit failure report
        - No silent partial success
        """
        mission_id = mission_payload.get("MISSION_ID", "UNKNOWN")
        agent_results: dict[str, dict[str, Any]] = {}
        tension_flags: list[str] = []

        for agent_name in self.EXECUTION_ORDER:
            try:
                dispatch_payload = self._build_dispatch(
                    mission_payload=mission_payload,
                    agent_name=agent_name,
                    prior_results=agent_results,
                )

                response = self.agents[agent_name].execute(dispatch_payload)

                agent_results[agent_name] = response

                tension = self._extract_tension(response)
                if tension:
                    tension_flags.extend(tension)

            except SchemaValidationError as e:
                return self._build_failure_report(
                    mission_id=mission_id,
                    failed_agent=agent_name,
                    error_type="SCHEMA_VALIDATION_ERROR",
                    error_message=str(e),
                    partial_results=agent_results,
                )

            except GateViolationError as e:
                return self._build_failure_report(
                    mission_id=mission_id,
                    failed_agent=agent_name,
                    error_type="GATE_VIOLATION_ERROR",
                    error_message=str(e),
                    error_details={"violations": e.violations},
                    partial_results=agent_results,
                )

            except LLMTransportError as e:
                return self._build_failure_report(
                    mission_id=mission_id,
                    failed_agent=agent_name,
                    error_type="LLM_TRANSPORT_ERROR",
                    error_message=str(e),
                    error_details={
                        "status_code": e.status_code,
                        "retry_count": e.retry_count,
                    },
                    partial_results=agent_results,
                )

            except AgentExecutionError as e:
                return self._build_failure_report(
                    mission_id=mission_id,
                    failed_agent=agent_name,
                    error_type="AGENT_EXECUTION_ERROR",
                    error_message=str(e),
                    partial_results=agent_results,
                )

            except Exception as e:
                return self._build_failure_report(
                    mission_id=mission_id,
                    failed_agent=agent_name,
                    error_type="UNEXPECTED_ERROR",
                    error_message=f"Unexpected error: {str(e)}",
                    partial_results=agent_results,
                )

        return self._build_success_report(
            mission_id=mission_id,
            agent_results=agent_results,
            tension_flags=tension_flags,
        )

    def _build_dispatch(
        self,
        mission_payload: dict[str, Any],
        agent_name: str,
        prior_results: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Build dispatch payload for specialist agent.

        Converts mission payload into agent-specific dispatch format.
        Includes prior agent results as context for sequential execution.
        """
        return {
            "MISSION_ID": mission_payload.get("MISSION_ID", "UNKNOWN"),
            "MISSION_CONTEXT": mission_payload.get("CONTEXT", ""),
            "DOMAIN_OBJECTIVE": self._get_domain_objective(agent_name, mission_payload),
            "INPUTS": {
                "objective": mission_payload.get("OBJECTIVE", ""),
                "constraints": mission_payload.get("CONSTRAINTS", {}),
                "prior_agent_outputs": prior_results,
            },
            "CONSTRAINTS": mission_payload.get("CONSTRAINTS", {}),
        }

    def _get_domain_objective(
        self, agent_name: str, mission_payload: dict[str, Any]
    ) -> str:
        """
        Get domain-specific objective for each agent.

        Hardcoded for MVP. Future: derive from mission analysis.
        """
        objectives = {
            "AKIRA": "Analyze budget structure and margin risk for this production",
            "RYU": "Assess logistics feasibility and crew requirements",
            "KAITO": "Design technical infrastructure and identify failure risks",
        }
        return objectives.get(agent_name, "Execute domain-specific analysis")

    def _extract_tension(self, response: dict[str, Any]) -> list[str]:
        """
        Extract cross-domain tension markers from agent response.

        Returns list of tension flags like [BUDGET>CREATIVE], [TECH>LOGISTICS].
        """
        tension_str = response.get("CROSS_DOMAIN_TENSION", "")

        if not tension_str or tension_str.strip().upper() == "NONE":
            return []

        markers = []
        for line in tension_str.split("\n"):
            line = line.strip()
            if line.startswith("[") and line.endswith("]"):
                markers.append(line)

        return markers

    def _build_success_report(
        self,
        mission_id: str,
        agent_results: dict[str, dict[str, Any]],
        tension_flags: list[str],
    ) -> dict[str, Any]:
        """Build structured success report."""
        return {
            "MISSION_ID": mission_id,
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": agent_results,
            "TENSION_DETECTED": len(tension_flags) > 0,
            "TENSION_FLAGS": tension_flags,
        }

    def _build_failure_report(
        self,
        mission_id: str,
        failed_agent: str,
        error_type: str,
        error_message: str,
        error_details: dict[str, Any] | None = None,
        partial_results: dict[str, dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Build structured failure report."""
        report = {
            "MISSION_ID": mission_id,
            "STATUS": "FAILED",
            "FAILED_AGENT": failed_agent,
            "ERROR_TYPE": error_type,
            "ERROR_MESSAGE": error_message,
        }

        if error_details:
            report["ERROR_DETAILS"] = error_details

        if partial_results:
            report["PARTIAL_RESULTS"] = partial_results

        return report

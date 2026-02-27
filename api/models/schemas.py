"""Pydantic schemas for API request/response contracts."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class MissionRequest(BaseModel):
    """
    Inbound mission request schema.

    Enforces strict typing with no optional drift.
    No extra fields allowed to prevent API pollution.
    """

    model_config = ConfigDict(extra="forbid")

    mission_id: str = Field(
        ...,
        min_length=1,
        description="Unique mission identifier",
    )
    objective: str = Field(
        ...,
        min_length=1,
        description="High-level mission goal",
    )
    context: str = Field(
        ...,
        description="Situational context for mission execution",
    )
    constraints: dict[str, Any] = Field(
        default_factory=dict,
        description="Known constraints and boundaries",
    )


class MissionResponse(BaseModel):
    """
    Outbound mission response schema.

    Maps cleanly to orchestrator output without exposing internal exceptions.
    Supports both SUCCESS and FAILED business outcomes.
    """

    model_config = ConfigDict(extra="forbid")

    mission_id: str = Field(..., description="Mission identifier")
    status: Literal["SUCCESS", "FAILED"] = Field(
        ...,
        description="Mission execution outcome",
    )

    # Success fields
    agent_results: dict[str, Any] | None = Field(
        None,
        description="Results from specialist agents (present on SUCCESS)",
    )
    tension_detected: bool | None = Field(
        None,
        description="Whether cross-domain tensions were detected",
    )
    tension_flags: list[str] | None = Field(
        None,
        description="List of tension markers (e.g., [BUDGET>CREATIVE])",
    )

    # Failure fields
    failed_agent: str | None = Field(
        None,
        description="Agent that caused failure (present on FAILED)",
    )
    error_type: str | None = Field(
        None,
        description="Error classification (present on FAILED)",
    )
    error_message: str | None = Field(
        None,
        description="Human-readable error description (present on FAILED)",
    )
    partial_results: dict[str, Any] | None = Field(
        None,
        description="Results from agents that succeeded before failure",
    )

"""Pydantic schemas for Phase 24 — SHOGUN Production Intelligence System.

No ORM models here. ProductionPackage is persisted via ShogunPackage (database/models.py).
Full ProductionPackage also returned in the HTTP response.
Audit log (SHOGUN_PRODUCTION_PACKAGE_CREATED) is the governance record.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Version constant — incremented when orchestration logic changes materially
# ---------------------------------------------------------------------------

SHOGUN_MODEL_VERSION = 1


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

class ProductionInput(BaseModel):
    """User-supplied production brief."""

    project_name: str = Field(..., min_length=1, max_length=200)
    production_type: Literal[
        "DOCUMENTARY", "COMMERCIAL", "LIVE_EVENT", "MUSIC_VIDEO",
        "FILM_TV", "CORPORATE", "SOCIAL_MEDIA",
    ]
    scale: Literal["MINIMAL", "STANDARD", "LARGE", "MEGA"]
    location: str = Field(..., min_length=1, max_length=200)
    duration_hours: float = Field(..., gt=0)
    budget: float = Field(..., gt=0)
    budget_currency: Literal["USD", "AUD", "EUR", "GBP"] = "USD"
    special_requirements: Optional[str] = Field(None, max_length=1000)


# ---------------------------------------------------------------------------
# Classification  (Phase A output — pure Python, 0 LLM calls)
# ---------------------------------------------------------------------------

class ProductionClassification(BaseModel):
    """SHOGUN's deterministic assessment of production complexity."""

    complexity: Literal["SIMPLE", "MEDIUM", "COMPLEX", "MEGA"]
    archetype: Literal[
        "RUN_AND_GUN", "BROADCAST", "COMMERCIAL",
        "SOCIAL", "CORPORATE", "NARRATIVE",
    ]
    budget_pressure: Literal["LOW", "MEDIUM", "HIGH"]


# ---------------------------------------------------------------------------
# Mandate  (what each specialist receives)
# ---------------------------------------------------------------------------

class MandatePacket(BaseModel):
    """Structured briefing sent to each specialist agent."""

    domain: str
    project_summary: str
    classification: ProductionClassification
    constraints: list[str]
    budget_range: str
    location: str
    duration_hours: float
    output_requirements: list[str]


# ---------------------------------------------------------------------------
# Declared Risk  (agent-reported risk, aggregated into the risk matrix)
# ---------------------------------------------------------------------------

class DeclaredRisk(BaseModel):
    """A production risk declared by a specialist agent."""

    type: Literal["TECHNICAL", "LOGISTICAL", "FINANCIAL", "CREATIVE"]
    description: str
    likelihood: Literal["LOW", "MEDIUM", "HIGH"]
    impact: Literal["LOW", "MEDIUM", "HIGH"]


# ---------------------------------------------------------------------------
# Domain Output  (what each specialist returns)
# ---------------------------------------------------------------------------

class DomainOutput(BaseModel):
    """Single-domain result from one specialist agent."""

    domain: Literal["TECHNICAL", "CREATIVE", "LOGISTICS", "FINANCE", "COMMUNICATION"]
    summary: str
    structured_output: dict
    cross_domain_tensions: list[str] = Field(
        default_factory=list,
        description="Declarative tension signals, e.g. ['CREATIVE>BUDGET']",
    )
    declared_risks: list[DeclaredRisk] = Field(
        default_factory=list,
        description="Agent-reported production risks for this domain.",
    )
    validation_gates: dict = Field(default_factory=dict)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    revision_required: bool = False


# ---------------------------------------------------------------------------
# Tension Resolution  (Phase D output — pure Python, 0 LLM calls)
# ---------------------------------------------------------------------------

class TensionResolution(BaseModel):
    """SHOGUN's deterministic resolution of a cross-domain tension."""

    tension: str
    action: str
    reason: str
    severity: Literal["INFO", "WARNING", "OVERRIDE"]


# ---------------------------------------------------------------------------
# Risk Entry  (Phase E output — pure Python, 0 LLM calls)
# ---------------------------------------------------------------------------

class RiskEntry(BaseModel):
    """Single risk item in the production risk matrix."""

    risk_type: Literal["TECHNICAL", "LOGISTICAL", "FINANCIAL", "CREATIVE"]
    description: str
    likelihood: Literal["LOW", "MEDIUM", "HIGH"]
    impact: Literal["LOW", "MEDIUM", "HIGH"]
    mitigation: str


# ---------------------------------------------------------------------------
# Final Production Package
# ---------------------------------------------------------------------------

class ProductionPackage(BaseModel):
    """Complete production intelligence package — returned in HTTP response and persisted."""

    reasoning_id: uuid.UUID
    org_id: uuid.UUID
    project_name: str
    classification: ProductionClassification
    technical: DomainOutput
    creative: DomainOutput
    logistics: DomainOutput
    finance: DomainOutput
    communication: DomainOutput       # AIKO — runs last, receives reconciled state
    risk_matrix: list[RiskEntry]
    tension_log: list[TensionResolution]
    total_tensions: int
    model_version: int = SHOGUN_MODEL_VERSION
    generated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

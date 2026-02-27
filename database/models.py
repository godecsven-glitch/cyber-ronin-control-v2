"""SQLAlchemy ORM models for Phases 18–23A: Production Readiness + Document System + Org + Identity.

All models use UUID PKs and UTC timestamps.
PostgreSQL JSONB used for readiness_snapshot fields.
All child entities CASCADE DELETE with their parent CallSheet.
"""

import uuid
from datetime import datetime, timezone, date

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Index,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ============================================================================
# CALL SHEET
# ============================================================================

class CallSheet(Base):
    """Core operational artifact. Root of the readiness domain."""

    __tablename__ = "call_sheets"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    production_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    shooting_day_id: Mapped[str] = mapped_column(String(255), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Minor version — incremented on structured block edits (between publish cycles)
    minor_version: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Rendered output
    html_content: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Latest readiness computation (JSONB)
    readiness_snapshot: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Self-referential versioning link
    previous_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Budget (1:1, stored inline to avoid extra join on every readiness calc)
    budget_total: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    budget_spent: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)

    # Override detection (Phase 20) — set when source data conflicts with document state
    override_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    override_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    override_detected_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Phase 22 — Org scoping
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Phase 23 — Org readiness weighting (nullable; falls back to equal weight)
    shoot_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Phase 23E — Project-level timezone override (nullable; resolver falls back to user/org)
    timezone: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Phase 25A — Project linkage (nullable; backwards-compatible with existing call sheets)
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Phase 25B — Call Sheet Engine
    frozen_payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    cs_status: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        default="draft",
    )
    generated_from_milestone_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("project_milestones.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    pdf_path: Mapped[str | None] = mapped_column(String(512), nullable=True)

    def is_editable(self) -> bool:
        """Draft sheets can be edited; locked/sent sheets cannot."""
        return self.cs_status in (None, "draft")

    # Relationships
    project: Mapped["Project | None"] = relationship("Project", back_populates="call_sheets")
    milestone: Mapped["ProjectMilestone | None"] = relationship(
        "ProjectMilestone", foreign_keys=[generated_from_milestone_id]
    )
    snapshots: Mapped[list["CallSheetSnapshot"]] = relationship(
        "CallSheetSnapshot", back_populates="call_sheet", cascade="all, delete-orphan"
    )
    crew: Mapped[list["CrewMember"]] = relationship(
        "CrewMember", back_populates="call_sheet", cascade="all, delete-orphan"
    )
    equipment: Mapped[list["Equipment"]] = relationship(
        "Equipment", back_populates="call_sheet", cascade="all, delete-orphan"
    )
    risks: Mapped[list["Risk"]] = relationship(
        "Risk", back_populates="call_sheet", cascade="all, delete-orphan"
    )
    location: Mapped["Location | None"] = relationship(
        "Location", back_populates="call_sheet", cascade="all, delete-orphan", uselist=False
    )
    editable_blocks: Mapped[list["DocumentEditableBlock"]] = relationship(
        "DocumentEditableBlock", back_populates="call_sheet", cascade="all, delete-orphan"
    )
    ai_suggestions: Mapped[list["DocumentAISuggestion"]] = relationship(
        "DocumentAISuggestion", back_populates="call_sheet", cascade="all, delete-orphan"
    )


# ============================================================================
# CALL SHEET SNAPSHOT (versioned, point-in-time)
# ============================================================================

class CallSheetSnapshot(Base):
    """Immutable point-in-time record of a call sheet + its readiness score."""

    __tablename__ = "call_sheet_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    html_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    readiness_snapshot: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Phase 22 — Org scoping
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Relationships
    call_sheet: Mapped["CallSheet"] = relationship("CallSheet", back_populates="snapshots")


# ============================================================================
# CREW MEMBER
# ============================================================================

class CrewMember(Base):
    """Individual crew member on a call sheet."""

    __tablename__ = "crew_members"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(255), nullable=False)
    is_department_head: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    contract_signed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Phase 21 — User Extensibility: custom role + certification compliance
    custom_role: Mapped[str | None] = mapped_column(String(100), nullable=True)
    certification_expiry: Mapped[date | None] = mapped_column(Date, nullable=True)
    documents_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    call_sheet: Mapped["CallSheet"] = relationship("CallSheet", back_populates="crew")


# ============================================================================
# EQUIPMENT
# ============================================================================

class Equipment(Base):
    """Equipment item required for a shoot day."""

    __tablename__ = "equipment"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    assigned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    conflict_flag: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Phase 21 — User Extensibility: tracking + compliance
    serial_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    owner: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    certification_expiry: Mapped[date | None] = mapped_column(Date, nullable=True)
    compliance_status: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    documentation_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    call_sheet: Mapped["CallSheet"] = relationship("CallSheet", back_populates="equipment")


# ============================================================================
# RISK
# ============================================================================

class Risk(Base):
    """Identified risk on a call sheet."""

    __tablename__ = "risks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(
        String(50), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(50), default="open", nullable=False
    )

    call_sheet: Mapped["CallSheet"] = relationship("CallSheet", back_populates="risks")


# ============================================================================
# LOCATION
# ============================================================================

class Location(Base):
    """Shooting location compliance record (1 per call sheet)."""

    __tablename__ = "locations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,   # 1:1 with call_sheet
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    permit_status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )
    insurance_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    compliance_status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )

    call_sheet: Mapped["CallSheet"] = relationship("CallSheet", back_populates="location")


# ============================================================================
# INTEGRITY EVENT (Phase 19 — Drift Monitor)
# ============================================================================

class IntegrityEvent(Base):
    """Persisted record of a significant readiness score change.

    Created by IntegrityMonitor when abs(delta) >= DRIFT_WARNING_THRESHOLD.
    Immutable once written — audit trail for operational integrity drift.
    """

    __tablename__ = "integrity_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
    )
    production_id: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    previous_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    new_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    delta: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    triggered_domain: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Phase 22 — Org scoping
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
    )

    __table_args__ = (
        Index("ix_integrity_events_call_sheet_id", "call_sheet_id"),
        Index("ix_integrity_events_production_id", "production_id"),
        Index("ix_integrity_events_org_id", "org_id"),
    )


# ============================================================================
# DOCUMENT EDITABLE BLOCK (Phase 20 — Structured Editing)
# ============================================================================

class DocumentEditableBlock(Base):
    """Audit-trailed editable content block within a document.

    Applies only to STRUCTURED_EDITABLE_BLOCK fields (e.g. notes, instructions).
    Each edit shifts current_value → previous_value, increments revision_number,
    and triggers a minor_version increment on CallSheet.
    Attempts to edit SYSTEM_LOCKED or DATA_BOUND fields are rejected at service layer.
    """

    __tablename__ = "document_editable_blocks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
    )
    field_id: Mapped[str] = mapped_column(String(100), nullable=False)
    current_value: Mapped[str] = mapped_column(Text, nullable=False)
    previous_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    edited_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    edited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    revision_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    call_sheet: Mapped["CallSheet"] = relationship(
        "CallSheet", back_populates="editable_blocks"
    )

    __table_args__ = (
        Index("ix_doc_editable_blocks_call_sheet_id", "call_sheet_id"),
        Index("ix_doc_editable_blocks_field_id", "field_id"),
    )


# ============================================================================
# DOCUMENT AI SUGGESTION (Phase 20 — AI-Suggested Blocks)
# ============================================================================

class DocumentAISuggestion(Base):
    """AI-generated content block requiring explicit human approval.

    Workflow: AI generates → status=pending → user approves/edits/rejects.
    Only approved suggestions are injected into the rendered document.
    ai_generated_value is immutable once stored.
    approved_value may differ from ai_generated_value (user may edit before approving).
    """

    __tablename__ = "document_ai_suggestions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
    )
    field_id: Mapped[str] = mapped_column(String(100), nullable=False)
    ai_generated_value: Mapped[str] = mapped_column(Text, nullable=False)
    approved_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    reviewed_by: Mapped[str | None] = mapped_column(String(255), nullable=True)

    call_sheet: Mapped["CallSheet"] = relationship(
        "CallSheet", back_populates="ai_suggestions"
    )

    __table_args__ = (
        Index("ix_doc_ai_suggestions_call_sheet_id", "call_sheet_id"),
        Index("ix_doc_ai_suggestions_field_id", "field_id"),
    )


# ============================================================================
# USER DOCUMENT (Phase 21 — User Extensibility)
# ============================================================================

class UserDocument(Base):
    """User-uploaded document attached to a production or entity.

    Documents are classified into strict categories (no free-text folders).
    Verification status gates readiness impact: required_for_readiness=True
    documents must be verified and non-expired to avoid readiness penalties.
    Equipment/crew compliance is enforced via linked_entity_type + linked_entity_id.
    
    Phase 26 — Document Center: Added folder-based organization matching production phases.
    """

    __tablename__ = "user_documents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    # Production / shoot-day scope (nullable = global library document)
    # index=True removed — ix_user_documents_production_id is declared in __table_args__
    production_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    shooting_day_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    # Phase 26 — Project linkage for Document Center
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Strict classification — no free-text categories
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    
    # Phase 26 — Folder-based organization (matches production phases)
    # Maps to: development, pre-production, production, post-production, delivery, client-management
    folder: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="pre-production"
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    file_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)  # bytes
    uploaded_by: Mapped[str] = mapped_column(String(255), nullable=False)
    uploaded_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    
    # Phase 26 — Version tracking
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    previous_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("user_documents.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Entity linkage (crew member, equipment item, location, etc.)
    linked_entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    linked_entity_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    # Verification workflow
    verification_status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )
    
    # Phase 26 — Approval workflow tracking
    reviewed_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    reviewed_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Optional expiry date (for permits, certifications, insurance policies)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    
    # Phase 26 — Expiration notification tracking
    expiry_warning_sent: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    expiry_warning_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # If True, readiness engine penalises when this doc is unverified or expired
    required_for_readiness: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Phase 22 — Org scoping
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Phase 23D — Soft archive (replaces hard DELETE; governance-critical data retained)
    archived_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    
    # Phase 26 — Storage provider tracking
    storage_provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="local"
    )
    # External storage ID (Google Drive file ID, S3 key, etc.)
    storage_external_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    # Secondary storage info (for hybrid mode)
    storage_secondary_provider: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )
    storage_secondary_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    __table_args__ = (
        Index("ix_user_documents_production_id", "production_id"),
        Index("ix_user_documents_project_id", "project_id"),
        Index("ix_user_documents_entity", "linked_entity_type", "linked_entity_id"),
        Index("ix_user_documents_org_id", "org_id"),
        Index("ix_user_documents_folder", "folder"),
        Index("ix_user_documents_status", "verification_status"),
        Index("ix_user_documents_expiry", "expiry_date"),
        Index("ix_user_documents_storage", "storage_provider"),
    )


# ============================================================================
# USER (Phase 23A — Identity Layer)
# ============================================================================

class User(Base):
    """Authenticated human user.

    Either password_hash OR google_sub must be non-null.
    Email is globally unique. google_sub is unique per provider.
    is_active=False blocks login without deleting the record.
    """

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    google_sub: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # Phase 23E — Personal timezone preference (IANA identifier, e.g. "Europe/Berlin")
    timezone: Mapped[str] = mapped_column(String(100), nullable=False, server_default="UTC")
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    
    # Email verification fields
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    email_verification_token: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    email_verification_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(
        "RefreshToken", back_populates="user", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_users_email", "email", unique=True),
        Index("ix_users_google_sub", "google_sub", unique=True),
        Index("ix_users_verification_token", "email_verification_token"),
    )


# ============================================================================
# REFRESH TOKEN (Phase 23A — Rotating Token Store)
# ============================================================================

class RefreshToken(Base):
    """Hashed refresh token record (plaintext never stored).

    Rotating scheme: each use revokes the previous token and issues a new one.
    is_revoked=True permanently invalidates the token without deleting the row
    (preserves audit trail for anomaly detection).
    """

    __tablename__ = "refresh_tokens"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="refresh_tokens")

    __table_args__ = (
        Index("ix_refresh_tokens_user_id", "user_id"),
        Index("ix_refresh_tokens_token_hash", "token_hash", unique=True),
    )


# ============================================================================
# ORGANIZATION (Phase 22 — Multi-Tenant Org Model)
# ============================================================================

class Organization(Base):
    """Agency or production company using the platform.

    Tier determines feature access and monthly usage caps.
    Status=suspended blocks all API key lookups for the org.
    """

    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    tier: Mapped[str] = mapped_column(
        String(50),
        default="free",
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(50),
        default="active",
        nullable=False,
    )
    # Phase 23E — Org-wide default timezone (IANA identifier, e.g. "America/New_York")
    default_timezone: Mapped[str] = mapped_column(String(100), nullable=False, server_default="UTC")
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    # Phase 25C — Plan architecture
    plan_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        default="starter",
    )
    plan_status: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        default="trialing",
    )
    plan_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    trial_ends_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    api_keys: Mapped[list["ApiKey"]] = relationship(
        "ApiKey", back_populates="organization", cascade="all, delete-orphan"
    )
    members: Mapped[list["OrgMember"]] = relationship(
        "OrgMember", back_populates="organization", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("ix_organizations_tier", "tier"),)


# ============================================================================
# API KEY (Phase 22 — Hashed key → Org resolution)
# ============================================================================

class ApiKey(Base):
    """Hashed API key mapped to an organization.

    The plaintext key is NEVER stored — only SHA256 hex digest (64 chars).
    Key format convention: cr_live_<random> for production, cr_test_<random> for staging.
    """

    __tablename__ = "api_keys"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    key_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    last_used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="api_keys"
    )

    __table_args__ = (
        Index("ix_api_keys_key_hash", "key_hash", unique=True),
        Index("ix_api_keys_org_id", "org_id"),
    )


# ============================================================================
# USAGE LOG (Phase 22 — Append-Only Billing Audit Trail)
# ============================================================================

class UsageLog(Base):
    """Immutable usage record written after every metered API call.

    NEVER update or delete rows from this table.
    resource_type is a normalized action name (e.g. 'publish') used for
    monthly cap queries — avoids path-pattern matching on the full endpoint.
    """

    __tablename__ = "usage_log"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
    )
    project_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    endpoint: Mapped[str] = mapped_column(String(500), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    compute_units: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    timestamp_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    __table_args__ = (
        Index("ix_usage_log_org_id", "org_id"),
        Index("ix_usage_log_org_timestamp", "org_id", "timestamp_utc"),
        Index(
            "ix_usage_log_org_resource_timestamp",
            "org_id", "resource_type", "timestamp_utc",
        ),
    )


# ============================================================================
# ORG MEMBER (Phase 23 — Permission Model)
# ============================================================================

class OrgMember(Base):
    """Organization membership + role for a user.

    Phase 23A adds 'owner' role (full control: manage members, publish, view org index).
    Phase 23B governance roles: project_lead, org_admin, executive remain for future use.
    can_view_org_index=True grants org index access to any role (overrides role-based check).

    user_id stores str(users.id) — string FK for forward/backward compat with pre-23A records.
    """

    __tablename__ = "org_members"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    # String to accommodate both pre-23A identifiers and new User UUIDs (stored as str)
    user_id: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        String(50),
        default="member",
        nullable=False,
    )
    can_view_org_index: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="members"
    )

    __table_args__ = (
        Index("ix_org_members_org_user", "org_id", "user_id", unique=True),
        Index("ix_org_members_org_id", "org_id"),
    )


# ============================================================================
# ORG READINESS SNAPSHOT (Phase 23 — Portfolio Index, Append-Only)
# ============================================================================

class OrgReadinessSnapshot(Base):
    """Append-only record of org-level weighted readiness score.

    Derived from call sheets in the org. Never manually set.
    Never overrides project-level readiness.
    calculation_version tracks formula changes for reproducibility.

    Phase 23B adds:
      - state: GREEN/YELLOW/RED classification of the score
      - breakdown_json: per-project scores + penalty multipliers applied
    """

    __tablename__ = "org_readiness_snapshot"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    readiness_score: Mapped[float] = mapped_column(Float, nullable=False)
    state: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    breakdown_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    project_count: Mapped[int] = mapped_column(Integer, nullable=False)
    calculation_version: Mapped[str] = mapped_column(String(50), nullable=False)
    timestamp_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    __table_args__ = (
        Index("ix_org_readiness_snapshot_org_id", "org_id"),
        Index("ix_org_readiness_snapshot_org_timestamp", "org_id", "timestamp_utc"),
    )


# ============================================================================
# ORG ALERT (Phase 23 — Governance Alert Trail, Append-Only)
# ============================================================================

class OrgAlert(Base):
    """Alert created when org readiness transitions INTO the red band.

    Trigger rule: previous state != RED and new state == RED.
    Repeated RED calculations do NOT create new alerts (prevents spam).

    Acknowledgment is mandatory but NON-BLOCKING — publish is never auto-locked.
    acknowledged_by/ack_timestamp_utc are set on acknowledgment (never cleared).
    No DELETE endpoint. No auto-resolve on score improvement.

    Phase 23C adds:
      - severity: "CRITICAL" for RED transitions (future: WARNING, INFO)
      - reason:   machine-readable cause ("ORG_ENTERED_RED")
      - metadata_json: contextual data (previous_score, new_score)
    """

    __tablename__ = "org_alerts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    previous_score: Mapped[float] = mapped_column(Float, nullable=False)
    current_score: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(50), nullable=False, default="CRITICAL")
    reason: Mapped[str] = mapped_column(String(100), nullable=False, default="ORG_ENTERED_RED")
    metadata_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    trigger_timestamp_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    acknowledged_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ack_timestamp_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    mitigation_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    escalations: Mapped[list["OrgAlertEscalation"]] = relationship(
        "OrgAlertEscalation", back_populates="alert", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_org_alerts_org_id", "org_id"),
    )


# ============================================================================
# ORG ALERT ESCALATION (Phase 23 — Escalation Audit Trail)
# ============================================================================

class OrgAlertEscalation(Base):
    """Created when an OrgAlert is unacknowledged past ALERT_ESCALATION_HOURS.

    Checked lazily on alert list fetch — no background scheduler required.
    Non-blocking: never prevents publish or any other operation.
    """

    __tablename__ = "org_alert_escalations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    alert_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("org_alerts.id", ondelete="CASCADE"),
        nullable=False,
    )
    escalated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    escalated_to: Mapped[str] = mapped_column(String(255), nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    alert: Mapped["OrgAlert"] = relationship("OrgAlert", back_populates="escalations")

    __table_args__ = (
        Index("ix_org_alert_escalations_alert_id", "alert_id"),
    )


# ============================================================================
# AUDIT LOG (Phase 23D — Append-Only Governance History)
# ============================================================================

class AuditLog(Base):
    """Immutable governance event record.

    Rules enforced at the service layer:
      - INSERT only. No UPDATE. No DELETE.
      - actor_id=None means the event was triggered by an automated system action
        (background job, expiry check, threshold trigger).
      - org_id is stored without a FK constraint so audit records survive
        org deletion (intentional — governance data must be retained).
      - metadata_json carries action-specific context (old/new values, scores, etc.)

    Integration points (Phase 23D):
      ROLE_CHANGED                   — OrgMember created or role updated
      DOCUMENT_STATUS_CHANGED        — UserDocument verification status change
      DOCUMENT_ARCHIVED              — UserDocument soft-archived
      PROJECT_READINESS_SNAPSHOT_CREATED — CallSheetSnapshot created on publish
      ORG_READINESS_SNAPSHOT_CREATED — OrgReadinessSnapshot created (Phase 23B hook)
      ALERT_CREATED                  — OrgAlert created (Phase 23C hook)
      ALERT_ACKNOWLEDGED             — OrgAlert acknowledged (Phase 23C hook)
    """

    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    # No FK — intentionally self-contained (survives referenced entity deletion)
    org_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    action_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    __table_args__ = (
        # Primary query pattern: paginated audit log for an org
        Index("ix_audit_logs_org_created_at", "org_id", "created_at"),
        # Entity lookup: find all events touching a specific entity
        Index("ix_audit_logs_entity", "entity_type", "entity_id"),
        # Filter indexes
        Index("ix_audit_logs_org_id", "org_id"),
        Index("ix_audit_logs_action_type", "action_type"),
        Index("ix_audit_logs_entity_type", "entity_type"),
        Index("ix_audit_logs_entity_id", "entity_id"),
    )


# ============================================================================
# SHOGUN PACKAGE (Phase 24 — Production Intelligence, Append-Only)
# ============================================================================

class ShogunPackage(Base):
    """Persisted SHOGUN production intelligence package.

    Stores the full ProductionPackage as JSONB for queryability.
    summary_hash provides a content fingerprint for deduplication checks.
    model_version tracks orchestration formula changes independently of
    the governance model versioning (calculation_version on OrgReadiness).

    Append-only. No UPDATE. No DELETE.
    reasoning_id is globally unique — used as the entity_id in audit log.
    """

    __tablename__ = "production_packages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
    )
    reasoning_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    classification_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    package_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    model_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    summary_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    __table_args__ = (
        Index("ix_production_packages_org_id", "org_id"),
        Index("ix_production_packages_reasoning_id", "reasoning_id", unique=True),
    )


# ============================================================================
# PROJECT (Phase 25A — Core Project Container)
# ============================================================================

class Project(Base):
    """Parent container for all production work.

    Every module (call sheets, budget lines, deliverables, legal docs)
    attaches to a Project via FK. Finance, delivery, and archive are
    mandatory modules; all others are optional and auto-configured by
    production_type on creation.
    """

    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    client_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    internal_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    client_ref_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    production_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    scale: Mapped[str] = mapped_column(
        String(50),
        default="standard",
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(50),
        default="active",
        nullable=False,
    )
    producer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    production_manager: Mapped[str | None] = mapped_column(String(255), nullable=True)
    executive_producer: Mapped[str | None] = mapped_column(String(255), nullable=True)
    finance_lead: Mapped[str | None] = mapped_column(String(255), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    target_delivery_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    estimated_duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    budget_total: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidentiality_level: Mapped[str] = mapped_column(String(50), nullable=False, default="internal")
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    phases: Mapped[list["ProjectPhase"]] = relationship(
        "ProjectPhase", back_populates="project", cascade="all, delete-orphan"
    )
    milestones: Mapped[list["ProjectMilestone"]] = relationship(
        "ProjectMilestone", back_populates="project", cascade="all, delete-orphan"
    )
    call_sheets: Mapped[list["CallSheet"]] = relationship(
        "CallSheet", back_populates="project"
    )
    scenes: Mapped[list["SceneBreakdown"]] = relationship(
        "SceneBreakdown", back_populates="project", cascade="all, delete-orphan"
    )
    budget_lines: Mapped[list["BudgetLine"]] = relationship(
        "BudgetLine", back_populates="project", cascade="all, delete-orphan"
    )
    crew_members: Mapped[list["ProjectCrewMember"]] = relationship(
        "ProjectCrewMember", back_populates="project", cascade="all, delete-orphan"
    )
    deliverables: Mapped[list["Deliverable"]] = relationship(
        "Deliverable", back_populates="project", cascade="all, delete-orphan"
    )
    project_locations: Mapped[list["ProjectLocation"]] = relationship(
        "ProjectLocation", back_populates="project", cascade="all, delete-orphan"
    )
    cast_members: Mapped[list["CastMember"]] = relationship(
        "CastMember", back_populates="project", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_projects_org_id", "org_id"),
        Index("ix_projects_status", "status"),
    )


# ============================================================================
# PROJECT PHASE (Phase 25A — Module Activation Matrix)
# ============================================================================

class ProjectPhase(Base):
    """One row per module per project. Tracks activation status.

    8 phases exist per project (development, pre_production, production,
    post_production, delivery, archive, finance, legal). Finance, delivery,
    and archive are always 'planned'; others auto-configured by production_type.
    """

    __tablename__ = "project_phases"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    phase: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="not_required",
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    owner: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="phases")

    __table_args__ = (
        UniqueConstraint("project_id", "phase", name="uq_project_phase"),
        Index("ix_project_phases_project_id", "project_id"),
    )


# ============================================================================
# PROJECT MILESTONE (Phase 25A — Calendar Events)
# ============================================================================

class ProjectMilestone(Base):
    """Calendar event tied to a project and optional module phase.

    Supports dependency tracking via self-referential FK.
    Completing a milestone records completed_at_utc automatically.
    """

    __tablename__ = "project_milestones"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    phase: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    owner: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )
    depends_on_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("project_milestones.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="milestones")

    __table_args__ = (Index("ix_project_milestones_project_id", "project_id"),)


# ============================================================================
# SCENE BREAKDOWN (Sprint 1 — Script/Scene Breakdown)
# ============================================================================

class SceneBreakdown(Base):
    """Individual scene entry in the project script breakdown.

    Tracks INT/EXT, location, description, D/N, pages, cast list,
    scheduled shoot day and ordering within that day.
    """

    __tablename__ = "scene_breakdowns"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    scene_number: Mapped[str] = mapped_column(String(20), nullable=False)
    int_ext: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="INT",
    )
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    day_night: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="D",
    )
    pages: Mapped[float | None] = mapped_column(Numeric(4, 2), nullable=True)
    cast_ids: Mapped[list | None] = mapped_column(JSONB, nullable=True, default=list)
    shoot_day: Mapped[int | None] = mapped_column(Integer, nullable=True)
    order_in_day: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    project: Mapped["Project"] = relationship("Project", back_populates="scenes")

    __table_args__ = (
        Index("ix_scene_breakdowns_project_id", "project_id"),
    )


# ============================================================================
# BUDGET LINE (Sprint 1 — Line-item Budget)
# ============================================================================

class BudgetLine(Base):
    """Individual budget line item for a project.

    Categorized by budget domain (above/below the line, equipment, etc.).
    total = qty * rate (caller must compute before write).
    actual_cost tracks real spend vs estimate.
    """

    __tablename__ = "budget_lines"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    qty: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=1)
    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    rate: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    total: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False, default=0)
    actual_cost: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="budget_lines")

    __table_args__ = (
        Index("ix_budget_lines_project_id", "project_id"),
        Index("ix_budget_lines_project_category", "project_id", "category"),
    )


# ============================================================================
# PROJECT CREW MEMBER (Sprint 2 — Crew Roster + Deal Memo Tracking)
# ============================================================================

class ProjectCrewMember(Base):
    """Project-level crew member with deal memo / contract tracking.

    Separate from the call-sheet-scoped CrewMember. Represents confirmed
    or prospective crew for the entire project with rate and signing status.
    """

    __tablename__ = "project_crew"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    day_rate: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    weekly_rate: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    contract_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    contract_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="pending",
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    union_affiliation: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="crew_members")

    __table_args__ = (
        Index("ix_project_crew_project_id", "project_id"),
        Index("ix_project_crew_project_department", "project_id", "department"),
    )


# ============================================================================
# DELIVERABLE (Sprint 2 — Per-project Delivery Requirements)
# ============================================================================

class Deliverable(Base):
    """Per-project output requirement with platform, format specs, and approval status.

    Represents what the production is working toward (e.g., broadcast cut,
    social versions, cinema DCP). Field `format` shadows the Python builtin —
    benign in SQLAlchemy/Pydantic context.
    """

    __tablename__ = "deliverables"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    platform: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    format: Mapped[str | None] = mapped_column(String(100), nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(50), nullable=True)
    frame_rate: Mapped[str | None] = mapped_column(String(20), nullable=True)
    aspect_ratio: Mapped[str | None] = mapped_column(String(20), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    assigned_to: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="pending",
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="deliverables")

    __table_args__ = (
        Index("ix_deliverables_project_id", "project_id"),
        Index("ix_deliverables_project_status", "project_id", "status"),
    )


# ============================================================================
# CALL SHEET EVENT (Phase 25C — Immutable lifecycle log)
# ============================================================================

class CallSheetEvent(Base):
    """Append-only record of every lifecycle transition on a call sheet.

    Events are written inside the same transaction as the triggering operation.
    No updates. No deletes.
    """

    __tablename__ = "call_sheet_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    call_sheet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("call_sheets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    actor_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )


# ============================================================================
# PROJECT LOCATION (Sprint 3A — project shoot location with permit tracking)
# ============================================================================

class ProjectLocation(Base):
    """Project-scoped shoot location with permit tracking and contact info.

    Locations feed directly into call sheet generation (address, parking,
    access notes) and permit compliance tracking.
    """

    __tablename__ = "project_locations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    location_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="primary",
    )
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    permit_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="not_required",
    )
    permit_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    contact_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    parking_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    access_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="project_locations")

    __table_args__ = (
        Index("ix_project_locations_project_id", "project_id"),
        Index("ix_project_locations_project_permit", "project_id", "permit_status"),
    )


# ============================================================================
# CAST MEMBER (Sprint 3B — project cast booking with agent info)
# ============================================================================

class CastMember(Base):
    """Project-scoped cast member with booking status and agent contact info.

    Separate from the crew roster. Represents on-screen talent with character
    assignments, rates, union status, and agent representation.
    """

    __tablename__ = "cast_members"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    character_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    role_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="supporting",
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="enquiry",
    )
    union_status: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    day_rate: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    guaranteed_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    agent_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    agent_email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    agent_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at_utc: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=_utcnow
    )

    project: Mapped["Project"] = relationship("Project", back_populates="cast_members")

    __table_args__ = (
        Index("ix_cast_members_project_id", "project_id"),
        Index("ix_cast_members_project_status", "project_id", "status"),
        Index("ix_cast_members_project_role", "project_id", "role_type"),
    )

"""Template Engine — deterministic document rendering pipeline.

Rendering pipeline (fixed order, no dynamic layout injection):
  1. Load Jinja2 template from templates/
  2. Bind deterministic data from domain objects (DATA_BOUND)
  3. Inject editable block values from DocumentEditableBlock table
  4. Inject approved AI suggestion values from DocumentAISuggestion table
  5. Render final HTML string
  6. Store as immutable CallSheetSnapshot

Field classification enforcement:
  - SYSTEM_LOCKED fields: rendered directly from computed values, never editable
  - DATA_BOUND fields: rendered from ORM objects, never directly editable in doc
  - STRUCTURED_EDITABLE_BLOCK: injected from DocumentEditableBlock (audited)
  - AI_SUGGESTED_BLOCK: injected only if status == "approved"

No runtime section creation. No dynamic layout injection.
"""

import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy.orm import Session

from backend.services.readiness_engine import ReadinessEngine
from backend.services.validation_engine import ValidationEngine
from core.constants import (
    EDITABLE_BLOCK_MAX_CHARS,
    EDITABLE_BLOCK_MAX_CHARS_NOTICE,
    FIELD_CLASSIFICATIONS,
    FIELD_TYPE_STRUCTURED_EDITABLE,
    FIELD_TYPE_AI_SUGGESTED,
    FIELD_TYPE_SYSTEM_LOCKED,
    FIELD_TYPE_DATA_BOUND,
    STRUCTURED_EDITABLE_FIELDS,
    AI_SUGGESTED_FIELDS,
)
from core.exceptions import (
    EditableBlockTooLongError,
    LockedFieldError,
)
from database.models import (
    CallSheet,
    CallSheetSnapshot,
    DocumentAISuggestion,
    DocumentEditableBlock,
)

# Resolve templates directory: project_root/templates/
_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates"

TEMPLATE_MAP: dict[str, str] = {
    "call_sheet":          "call_sheet.html",
    "crew_list":           "crew_list.html",
    "equipment_manifest":  "equipment_manifest.html",
    "budget_summary":      "budget_summary.html",
    "risk_report":         "risk_report.html",
    "operational_notice":  "operational_notice.html",
}


def _build_jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


_env: Environment | None = None


def _get_env() -> Environment:
    global _env
    if _env is None:
        _env = _build_jinja_env()
    return _env


# ============================================================================
# SERVICE
# ============================================================================

class TemplateEngine:
    """
    Deterministic document rendering from prebuilt templates.

    Usage:
        engine = TemplateEngine()
        snapshot = engine.render(db, call_sheet_id, template_name="call_sheet")
    """

    def __init__(self, readiness_engine: ReadinessEngine | None = None):
        self._readiness_engine = readiness_engine or ReadinessEngine(ValidationEngine())

    # ------------------------------------------------------------------ #
    # STRUCTURED BLOCK EDITING                                             #
    # ------------------------------------------------------------------ #

    def edit_block(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        field_id: str,
        value: str,
        edited_by: str | None = None,
    ) -> DocumentEditableBlock:
        """
        Edit a STRUCTURED_EDITABLE_BLOCK field on a document.

        Rules:
          - SYSTEM_LOCKED and DATA_BOUND fields → LockedFieldError
          - AI_SUGGESTED_BLOCK fields → LockedFieldError (use approve_suggestion instead)
          - Value must not exceed character limit → EditableBlockTooLongError
          - Existing block: previous_value = current_value, revision_number += 1
          - No existing block: revision_number = 1
          - CallSheet.minor_version incremented on every successful edit.

        Returns:
            The created or updated DocumentEditableBlock.
        """
        field_type = FIELD_CLASSIFICATIONS.get(field_id)

        if field_type in (FIELD_TYPE_SYSTEM_LOCKED, FIELD_TYPE_DATA_BOUND):
            raise LockedFieldError(field_id, field_type or "UNKNOWN")

        if field_type == FIELD_TYPE_AI_SUGGESTED:
            raise LockedFieldError(
                field_id,
                "AI_SUGGESTED_BLOCK — use the suggestions approval endpoint instead",
            )

        # Character limit
        max_chars = (
            EDITABLE_BLOCK_MAX_CHARS_NOTICE
            if field_id == "notice_body"
            else EDITABLE_BLOCK_MAX_CHARS
        )
        if len(value) > max_chars:
            raise EditableBlockTooLongError(field_id, len(value), max_chars)

        # Upsert block
        existing = (
            db.query(DocumentEditableBlock)
            .filter(
                DocumentEditableBlock.call_sheet_id == call_sheet_id,
                DocumentEditableBlock.field_id == field_id,
            )
            .first()
        )

        if existing:
            existing.previous_value = existing.current_value
            existing.current_value = value
            existing.edited_by = edited_by
            existing.edited_at = datetime.now(timezone.utc)
            existing.revision_number += 1
            block = existing
        else:
            block = DocumentEditableBlock(
                call_sheet_id=call_sheet_id,
                field_id=field_id,
                current_value=value,
                previous_value=None,
                edited_by=edited_by,
                edited_at=datetime.now(timezone.utc),
                revision_number=1,
            )
            db.add(block)

        # Increment minor version on the call sheet
        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet:
            call_sheet.minor_version += 1

        db.commit()
        db.refresh(block)
        return block

    def reset_block(
        self, db: Session, call_sheet_id: uuid.UUID, field_id: str
    ) -> None:
        """
        Delete a structured editable block, reverting to the system default (empty).

        Increments minor_version (reset is still an edit event).
        """
        block = (
            db.query(DocumentEditableBlock)
            .filter(
                DocumentEditableBlock.call_sheet_id == call_sheet_id,
                DocumentEditableBlock.field_id == field_id,
            )
            .first()
        )
        if block:
            db.delete(block)
            call_sheet = db.get(CallSheet, call_sheet_id)
            if call_sheet:
                call_sheet.minor_version += 1
            db.commit()

    def get_block(
        self, db: Session, call_sheet_id: uuid.UUID, field_id: str
    ) -> DocumentEditableBlock | None:
        """Retrieve a single editable block by field_id."""
        return (
            db.query(DocumentEditableBlock)
            .filter(
                DocumentEditableBlock.call_sheet_id == call_sheet_id,
                DocumentEditableBlock.field_id == field_id,
            )
            .first()
        )

    # ------------------------------------------------------------------ #
    # AI SUGGESTION WORKFLOW                                               #
    # ------------------------------------------------------------------ #

    def submit_ai_suggestion(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        field_id: str,
        ai_generated_value: str,
    ) -> DocumentAISuggestion:
        """
        Store an AI-generated suggestion for a field (status=pending).

        If a previous pending suggestion exists for this field, it is replaced.
        Only AI_SUGGESTED_BLOCK fields are accepted.
        """
        if field_id not in AI_SUGGESTED_FIELDS:
            raise LockedFieldError(
                field_id,
                f"Only AI_SUGGESTED_BLOCK fields accept suggestions. "
                f"'{field_id}' is not in the approved AI suggestion field list.",
            )

        # Replace any existing pending suggestion
        existing = (
            db.query(DocumentAISuggestion)
            .filter(
                DocumentAISuggestion.call_sheet_id == call_sheet_id,
                DocumentAISuggestion.field_id == field_id,
                DocumentAISuggestion.status == "pending",
            )
            .first()
        )
        if existing:
            db.delete(existing)
            db.flush()

        suggestion = DocumentAISuggestion(
            call_sheet_id=call_sheet_id,
            field_id=field_id,
            ai_generated_value=ai_generated_value,
            approved_value=None,
            status="pending",
        )
        db.add(suggestion)
        db.commit()
        db.refresh(suggestion)
        return suggestion

    def approve_suggestion(
        self,
        db: Session,
        suggestion_id: uuid.UUID,
        approved_value: str | None = None,
        reviewed_by: str | None = None,
    ) -> DocumentAISuggestion:
        """
        Approve an AI suggestion. Optionally provide edited approved_value.

        approved_value defaults to ai_generated_value if not provided.
        """
        suggestion = db.get(DocumentAISuggestion, suggestion_id)
        if suggestion is None:
            raise ValueError(f"Suggestion {suggestion_id} not found")

        suggestion.approved_value = approved_value or suggestion.ai_generated_value
        suggestion.status = "approved"
        suggestion.reviewed_at = datetime.now(timezone.utc)
        suggestion.reviewed_by = reviewed_by
        db.commit()
        db.refresh(suggestion)
        return suggestion

    def reject_suggestion(
        self,
        db: Session,
        suggestion_id: uuid.UUID,
        reviewed_by: str | None = None,
    ) -> DocumentAISuggestion:
        """Reject an AI suggestion."""
        suggestion = db.get(DocumentAISuggestion, suggestion_id)
        if suggestion is None:
            raise ValueError(f"Suggestion {suggestion_id} not found")

        suggestion.status = "rejected"
        suggestion.reviewed_at = datetime.now(timezone.utc)
        suggestion.reviewed_by = reviewed_by
        db.commit()
        db.refresh(suggestion)
        return suggestion

    # ------------------------------------------------------------------ #
    # RENDERING PIPELINE                                                   #
    # ------------------------------------------------------------------ #

    def render(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        template_name: str = "call_sheet",
    ) -> CallSheetSnapshot:
        """
        Full rendering pipeline:
          1. Load template
          2. Bind deterministic data (domain objects)
          3. Inject editable block values
          4. Inject approved AI suggestion values
          5. Render HTML
          6. Store immutable snapshot, increment major version

        Returns:
            The created CallSheetSnapshot (immutable, with html_content set).

        Raises:
            ValueError: call sheet not found or template name not recognised.
        """
        if template_name not in TEMPLATE_MAP:
            raise ValueError(
                f"Unknown template '{template_name}'. "
                f"Valid options: {list(TEMPLATE_MAP.keys())}"
            )

        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")

        context = self._build_context(db, call_sheet, template_name)
        html = self._render_html(template_name, context)

        # Persist rendered HTML on call sheet
        call_sheet.html_content = html
        call_sheet.generated_at = datetime.now(timezone.utc)

        # Recalculate readiness for snapshot
        result = self._readiness_engine.calculate(db, call_sheet_id)
        call_sheet.readiness_snapshot = result.to_dict()

        # Create immutable snapshot
        snapshot = CallSheetSnapshot(
            call_sheet_id=call_sheet_id,
            version=call_sheet.version,
            html_content=html,
            readiness_snapshot=result.to_dict(),
        )
        db.add(snapshot)

        # Increment major version, reset minor version
        call_sheet.version += 1
        call_sheet.minor_version = 0

        db.commit()
        db.refresh(snapshot)
        return snapshot

    def render_html_only(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        template_name: str = "call_sheet",
    ) -> str:
        """
        Render HTML without creating a snapshot or incrementing version.
        Use for preview purposes only.
        """
        if template_name not in TEMPLATE_MAP:
            raise ValueError(f"Unknown template '{template_name}'")

        call_sheet = db.get(CallSheet, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")

        context = self._build_context(db, call_sheet, template_name)
        return self._render_html(template_name, context)

    # ------------------------------------------------------------------ #
    # INTERNAL: CONTEXT BUILDER                                            #
    # ------------------------------------------------------------------ #

    def _build_context(
        self,
        db: Session,
        call_sheet: CallSheet,
        template_name: str,
    ) -> dict[str, Any]:
        """Assemble full template context from domain + block + AI data."""

        # Readiness figures (SYSTEM_LOCKED)
        readiness = call_sheet.readiness_snapshot or {}
        readiness_score = readiness.get("readiness_score", 0.0)
        is_ready = readiness.get("is_ready", False)
        sub_scores = readiness.get("sub_scores", {})

        # Budget variance (SYSTEM_LOCKED computed)
        budget_variance_pct: str | None = None
        if call_sheet.budget_total and call_sheet.budget_spent:
            total = float(call_sheet.budget_total)
            spent = float(call_sheet.budget_spent)
            if total > 0:
                budget_variance_pct = f"{abs(spent - total) / total * 100:.1f}%"

        # Crew aggregations
        crew = call_sheet.crew or []
        dept_head_count = sum(1 for m in crew if m.is_department_head)
        contracts_signed = sum(1 for m in crew if m.contract_signed)
        departments = sorted({m.department for m in crew})
        crew_by_department: dict[str, list] = {}
        for dept in departments:
            crew_by_department[dept] = [m for m in crew if m.department == dept]

        # Risk aggregations
        risks = call_sheet.risks or []
        open_risks = [r for r in risks if r.status == "open"]
        open_risk_count = len(open_risks)
        resolved_risk_count = sum(1 for r in risks if r.status == "resolved")
        high_risk_count = sum(1 for r in open_risks if r.severity == "high")
        medium_risk_count = sum(1 for r in open_risks if r.severity == "medium")
        low_risk_count = sum(1 for r in open_risks if r.severity == "low")

        # Equipment aggregations
        equipment = call_sheet.equipment or []
        assigned_count = sum(1 for e in equipment if e.assigned)
        unassigned_count = len(equipment) - assigned_count
        conflict_count = sum(1 for e in equipment if e.conflict_flag)

        # Version display: "v{major}.{minor}"
        version_display = f"v{call_sheet.version}.{call_sheet.minor_version}"

        # Generated timestamp (ISO, UTC)
        generated_at = call_sheet.generated_at.strftime("%Y-%m-%d %H:%M UTC")

        # ── Editable blocks ───────────────────────────────────────────── #
        blocks = {
            b.field_id: b.current_value
            for b in (
                db.query(DocumentEditableBlock)
                .filter(DocumentEditableBlock.call_sheet_id == call_sheet.id)
                .all()
            )
        }

        # ── AI suggestions (approved only) ────────────────────────────── #
        ai_values: dict[str, str] = {}
        ai_statuses: dict[str, str] = {}
        for field_id in AI_SUGGESTED_FIELDS:
            suggestion = (
                db.query(DocumentAISuggestion)
                .filter(
                    DocumentAISuggestion.call_sheet_id == call_sheet.id,
                    DocumentAISuggestion.field_id == field_id,
                )
                .order_by(DocumentAISuggestion.created_at.desc())
                .first()
            )
            if suggestion:
                ai_statuses[field_id] = suggestion.status
                if suggestion.status == "approved":
                    ai_values[field_id] = suggestion.approved_value or ""
            else:
                ai_statuses[field_id] = "pending"

        return {
            # Identity
            "production_id":        call_sheet.production_id,
            "production_name":      call_sheet.production_id,  # display label
            "shooting_day_id":      call_sheet.shooting_day_id,
            "document_type":        template_name.replace("_", " ").title(),
            "version_display":      version_display,
            "generated_at":         generated_at,

            # Override detection
            "override_flag":        call_sheet.override_flag,
            "override_reason":      call_sheet.override_reason,

            # SYSTEM_LOCKED readiness fields
            "readiness_score":      readiness_score,
            "is_ready":             is_ready,
            "budget_score":         sub_scores.get("budget"),
            "risk_score":           sub_scores.get("risk"),
            "equipment_score":      sub_scores.get("equipment"),
            "budget_variance_pct":  budget_variance_pct,

            # DATA_BOUND budget
            "budget_total":         float(call_sheet.budget_total) if call_sheet.budget_total else None,
            "budget_spent":         float(call_sheet.budget_spent) if call_sheet.budget_spent else None,

            # DATA_BOUND domain objects
            "crew":                 crew,
            "equipment":            equipment,
            "risks":                risks,
            "location":             call_sheet.location,

            # Computed aggregations (SYSTEM_LOCKED)
            "dept_head_count":      dept_head_count,
            "contracts_signed":     contracts_signed,
            "departments":          departments,
            "crew_by_department":   crew_by_department,
            "open_risk_count":      open_risk_count,
            "resolved_risk_count":  resolved_risk_count,
            "high_risk_count":      high_risk_count,
            "medium_risk_count":    medium_risk_count,
            "low_risk_count":       low_risk_count,
            "assigned_count":       assigned_count,
            "unassigned_count":     unassigned_count,
            "conflict_count":       conflict_count,

            # STRUCTURED_EDITABLE_BLOCK values (from DB blocks, or empty string)
            "call_sheet_notes":     blocks.get("call_sheet_notes", ""),
            "special_instructions": blocks.get("special_instructions", ""),
            "safety_reminders":     blocks.get("safety_reminders", ""),
            "additional_comments":  blocks.get("additional_comments", ""),
            "crew_list_notes":      blocks.get("crew_list_notes", ""),
            "equipment_notes":      blocks.get("equipment_notes", ""),
            "budget_notes":         blocks.get("budget_notes", ""),
            "risk_mitigation_notes": blocks.get("risk_mitigation_notes", ""),
            "notice_body":          blocks.get("notice_body", ""),
            "operational_notes":    blocks.get("operational_notes", ""),

            # AI_SUGGESTED_BLOCK values (approved only)
            "risk_summary":           ai_values.get("risk_summary", ""),
            "risk_summary_status":    ai_statuses.get("risk_summary", "pending"),
            "weather_advisory":       ai_values.get("weather_advisory", ""),
            "weather_advisory_status": ai_statuses.get("weather_advisory", "pending"),
            "safety_narrative":       ai_values.get("safety_narrative", ""),
            "safety_narrative_status": ai_statuses.get("safety_narrative", "pending"),

            # Passthrough for operational_notice
            "timeline_notes":       blocks.get("timeline_notes", ""),
        }

    def _render_html(self, template_name: str, context: dict[str, Any]) -> str:
        """Load and render a Jinja2 template with the given context."""
        env = _get_env()
        template_file = TEMPLATE_MAP[template_name]
        template = env.get_template(template_file)
        return template.render(**context)

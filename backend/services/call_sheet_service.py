"""Call Sheet Service — CRUD + readiness calculation + snapshot management."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.services import audit_service
from backend.services.readiness_engine import ReadinessEngine, ReadinessResult
from backend.services.validation_engine import ValidationEngine
from core.constants import READINESS_THRESHOLD
from core.exceptions import ReadinessThresholdError
from database.models import (
    CallSheet,
    CallSheetEvent,
    CallSheetSnapshot,
    CrewMember,
    Equipment,
    Location,
    Project,
    ProjectMilestone,
    Risk,
)


class CallSheetService:
    """
    Single service for all call sheet operations.

    Handles:
    - Creation and retrieval
    - Sub-entity CRUD (crew, equipment, risk, location, budget)
    - Readiness score calculation
    - Snapshot creation on publish
    - Drift detection via IntegrityMonitor (injected)
    """

    def __init__(
        self,
        readiness_engine: ReadinessEngine | None = None,
        integrity_monitor=None,  # IntegrityMonitor | None — lazy import avoids circular
    ):
        self._readiness_engine = readiness_engine or ReadinessEngine(ValidationEngine())
        if integrity_monitor is None:
            from backend.services.integrity_monitor import IntegrityMonitor
            integrity_monitor = IntegrityMonitor(self._readiness_engine)
        self._integrity_monitor = integrity_monitor

    # ------------------------------------------------------------------ #
    # CORE CRUD                                                            #
    # ------------------------------------------------------------------ #

    def create(
        self,
        db: Session,
        production_id: str,
        shooting_day_id: str,
    ) -> CallSheet:
        """Create a new call sheet."""
        call_sheet = CallSheet(
            production_id=production_id,
            shooting_day_id=shooting_day_id,
        )
        db.add(call_sheet)
        db.commit()
        db.refresh(call_sheet)
        return call_sheet

    def get(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheet | None:
        """Get a call sheet by ID. Returns None if not found."""
        return db.get(CallSheet, call_sheet_id)

    def get_or_404(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheet:
        """Get a call sheet by ID. Raises ValueError if not found."""
        call_sheet = self.get(db, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")
        return call_sheet

    # ------------------------------------------------------------------ #
    # READINESS                                                            #
    # ------------------------------------------------------------------ #

    def calculate_readiness(
        self, db: Session, call_sheet_id: uuid.UUID
    ) -> ReadinessResult:
        """
        Calculate and persist the readiness score.

        Stores result in call_sheet.readiness_snapshot (JSONB).
        Returns full ReadinessResult with all sub-scores.
        """
        result = self._readiness_engine.calculate(db, call_sheet_id)

        call_sheet = self.get_or_404(db, call_sheet_id)
        call_sheet.readiness_snapshot = result.to_dict()
        db.commit()

        return result

    # ------------------------------------------------------------------ #
    # SNAPSHOT (publish)                                                   #
    # ------------------------------------------------------------------ #

    def publish(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheetSnapshot:
        """
        Publish a call sheet: compute readiness, create immutable snapshot.

        Increments version on the call sheet.
        Returns the created snapshot.
        """
        # Recalculate before publishing — enforce hard readiness gate
        result = self._readiness_engine.calculate(db, call_sheet_id)
        if not result.is_ready:
            raise ReadinessThresholdError(result.readiness_score, READINESS_THRESHOLD)

        call_sheet = self.get_or_404(db, call_sheet_id)

        call_sheet.readiness_snapshot = result.to_dict()
        call_sheet.published = True

        snapshot = CallSheetSnapshot(
            call_sheet_id=call_sheet.id,
            version=call_sheet.version,
            html_content=call_sheet.html_content,
            readiness_snapshot=result.to_dict(),
        )
        db.add(snapshot)

        call_sheet.version += 1

        # Audit: project readiness snapshot created
        # actor_id=None — publish is initiated by an API call but this service
        # layer has no access to the requesting user; the route layer may pass
        # actor_id in future when the service signature is extended.
        if call_sheet.org_id is not None:
            state = (
                "GREEN" if result.readiness_score >= 75
                else "YELLOW" if result.readiness_score >= 50
                else "RED"
            )
            audit_service.log_event(
                db,
                org_id=call_sheet.org_id,
                actor_id=None,
                action_type="PROJECT_READINESS_SNAPSHOT_CREATED",
                entity_type="PROJECT",
                entity_id=call_sheet.id,
                metadata={
                    "score": round(result.readiness_score, 2),
                    "state": state,
                    "model_version": "v1.0",
                },
            )

        db.commit()
        db.refresh(snapshot)
        return snapshot

    def get_snapshots(
        self, db: Session, call_sheet_id: uuid.UUID
    ) -> list[CallSheetSnapshot]:
        """Return all snapshots for a call sheet, newest first."""
        self.get_or_404(db, call_sheet_id)  # 404 guard
        return (
            db.query(CallSheetSnapshot)
            .filter(CallSheetSnapshot.call_sheet_id == call_sheet_id)
            .order_by(CallSheetSnapshot.created_at.desc())
            .all()
        )

    # ------------------------------------------------------------------ #
    # SUB-ENTITY CRUD                                                      #
    # ------------------------------------------------------------------ #

    def add_crew(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        name: str,
        role: str,
        department: str,
        is_department_head: bool = False,
        contract_signed: bool = False,
    ) -> CrewMember:
        """Add a crew member to a call sheet."""
        self.get_or_404(db, call_sheet_id)
        member = CrewMember(
            call_sheet_id=call_sheet_id,
            name=name,
            role=role,
            department=department,
            is_department_head=is_department_head,
            contract_signed=contract_signed,
        )
        db.add(member)
        db.commit()
        db.refresh(member)
        self._integrity_monitor.handle_domain_change(db, call_sheet_id, "crew")
        return member

    def add_equipment(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        name: str,
        category: str | None = None,
        assigned: bool = False,
        conflict_flag: bool = False,
    ) -> Equipment:
        """Add an equipment item to a call sheet."""
        self.get_or_404(db, call_sheet_id)
        item = Equipment(
            call_sheet_id=call_sheet_id,
            name=name,
            category=category,
            assigned=assigned,
            conflict_flag=conflict_flag,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        self._integrity_monitor.handle_domain_change(db, call_sheet_id, "equipment")
        return item

    def add_risk(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        description: str,
        severity: str,
        status: str = "open",
    ) -> Risk:
        """Add a risk to a call sheet."""
        self.get_or_404(db, call_sheet_id)
        risk = Risk(
            call_sheet_id=call_sheet_id,
            description=description,
            severity=severity,
            status=status,
        )
        db.add(risk)
        db.commit()
        db.refresh(risk)
        self._integrity_monitor.handle_domain_change(db, call_sheet_id, "risk")
        return risk

    def set_location(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        name: str,
        permit_status: str = "pending",
        insurance_verified: bool = False,
        compliance_status: str = "pending",
    ) -> Location:
        """
        Set or replace the location on a call sheet.

        Since location is 1:1, existing location is replaced if present.
        """
        call_sheet = self.get_or_404(db, call_sheet_id)

        if call_sheet.location:
            db.delete(call_sheet.location)
            db.flush()

        location = Location(
            call_sheet_id=call_sheet_id,
            name=name,
            permit_status=permit_status,
            insurance_verified=insurance_verified,
            compliance_status=compliance_status,
        )
        db.add(location)
        db.commit()
        db.refresh(location)
        self._integrity_monitor.handle_domain_change(db, call_sheet_id, "location")
        return location

    def set_budget(
        self,
        db: Session,
        call_sheet_id: uuid.UUID,
        budget_total: Decimal,
        budget_spent: Decimal,
    ) -> CallSheet:
        """Set or update the budget on a call sheet."""
        call_sheet = self.get_or_404(db, call_sheet_id)
        call_sheet.budget_total = budget_total
        call_sheet.budget_spent = budget_spent
        db.commit()
        db.refresh(call_sheet)
        self._integrity_monitor.handle_domain_change(db, call_sheet_id, "budget")
        return call_sheet

    # ------------------------------------------------------------------ #
    # PHASE 25B — ENGINE: generate / lock / duplicate / mark_sent         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _log_cs_event(
        db: Session,
        cs: CallSheet,
        event_type: str,
        actor_id: uuid.UUID | None = None,
    ) -> None:
        """Insert a CallSheetEvent row (called inside same transaction as the action)."""
        db.add(CallSheetEvent(
            call_sheet_id=cs.id,
            org_id=cs.org_id,
            event_type=event_type,
            actor_id=actor_id,
        ))

    @staticmethod
    def _build_frozen_payload(cs: CallSheet) -> dict:
        """Serialise a call sheet's live state into a plain dict snapshot.

        Includes all scalar fields relevant to rendering a PDF.  Relational data
        (crew, equipment, risks, location) is not snapshotted here — the intent
        is to freeze the scheduling/identity fields at lock time so that later
        edits to the linked milestone or project name do not mutate the locked
        document.
        """
        def _str(v) -> str | None:
            return str(v) if v is not None else None

        def _iso(v) -> str | None:
            """Return ISO string; handles date/datetime objects and plain strings."""
            if v is None:
                return None
            return v.isoformat() if hasattr(v, "isoformat") else str(v)

        return {
            "call_sheet_id": _str(cs.id),
            "org_id": _str(cs.org_id),
            "project_id": _str(cs.project_id),
            "production_id": cs.production_id,
            "shooting_day_id": cs.shooting_day_id,
            "shoot_date": _iso(cs.shoot_date),
            "version": cs.version,
            "cs_status": cs.cs_status,
            "generated_from_milestone_id": _str(cs.generated_from_milestone_id),
            "html_content": cs.html_content,
            "locked_at": _iso(cs.locked_at),
        }

    def generate_for_project(
        self,
        db: Session,
        org_id: uuid.UUID,
        project_id: uuid.UUID,
        milestone_id: uuid.UUID,
        shoot_date: str,
        general_call_time: str | None = None,
        notes: str | None = None,
    ) -> CallSheet:
        """Create a new versioned draft call sheet for a project milestone.

        Version increments per project (max existing + 1).
        Always creates a new row — never overwrites a draft.
        """
        from fastapi import HTTPException, status as http_status

        from backend.services.project_service import _enforce_plan_limits
        _enforce_plan_limits(db, org_id)

        project = db.query(Project).filter(
            Project.id == project_id, Project.org_id == org_id
        ).first()
        if project is None:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND,
                                detail="Project not found.")

        milestone = db.query(ProjectMilestone).filter(
            ProjectMilestone.id == milestone_id,
            ProjectMilestone.project_id == project_id,
        ).first()
        if milestone is None:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND,
                                detail="Milestone not found on this project.")

        # Determine next version number within this project
        max_version = db.query(func.max(CallSheet.version)).filter(
            CallSheet.project_id == project_id
        ).scalar()
        next_version = (max_version or 0) + 1

        # Use project name as production_id; shoot_date as shooting_day_id
        production_id = project.name
        shooting_day_id = shoot_date

        cs = CallSheet(
            org_id=org_id,
            project_id=project_id,
            generated_from_milestone_id=milestone_id,
            production_id=production_id,
            shooting_day_id=shooting_day_id,
            shoot_date=shoot_date,
            version=next_version,
            cs_status="draft",
            html_content=notes,
        )
        db.add(cs)
        db.flush()  # get cs.id before logging event
        self._log_cs_event(db, cs, "generated")
        db.commit()
        db.refresh(cs)
        return cs

    def lock_call_sheet(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheet:
        """Freeze a draft call sheet.  Locked sheets cannot be edited.

        Raises HTTPException 409 if already locked/sent.
        """
        from fastapi import HTTPException, status as http_status

        cs = self.get_or_404(db, call_sheet_id)
        if cs.cs_status in ("locked", "sent"):
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail=f"Call sheet is already '{cs.cs_status}'.",
            )
        cs.cs_status = "locked"
        cs.locked_at = datetime.now(timezone.utc)
        cs.frozen_payload = self._build_frozen_payload(cs)
        self._log_cs_event(db, cs, "locked")
        db.commit()
        db.refresh(cs)
        return cs

    def duplicate_call_sheet(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheet:
        """Create a new draft revision from any existing call sheet.

        Copies project/milestone/shoot_date; increments version within the project.
        Source sheet may be locked or sent — duplicate is always draft.
        """
        from fastapi import HTTPException, status as http_status

        src = self.get_or_404(db, call_sheet_id)
        if src.project_id is None:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="Only project-linked call sheets can be duplicated via this endpoint.",
            )

        max_version = db.query(func.max(CallSheet.version)).filter(
            CallSheet.project_id == src.project_id
        ).scalar()
        next_version = (max_version or 0) + 1

        new_cs = CallSheet(
            org_id=src.org_id,
            project_id=src.project_id,
            generated_from_milestone_id=src.generated_from_milestone_id,
            production_id=src.production_id,
            shooting_day_id=src.shooting_day_id,
            shoot_date=src.shoot_date,
            version=next_version,
            cs_status="draft",
            html_content=src.html_content,
        )
        db.add(new_cs)
        db.flush()  # get new_cs.id before logging event
        self._log_cs_event(db, new_cs, "duplicated")
        db.commit()
        db.refresh(new_cs)
        return new_cs

    def mark_sent(self, db: Session, call_sheet_id: uuid.UUID) -> CallSheet:
        """Mark a locked call sheet as sent.

        Raises HTTPException 422 if not locked.
        """
        from fastapi import HTTPException, status as http_status

        cs = self.get_or_404(db, call_sheet_id)
        if cs.cs_status != "locked":
            raise HTTPException(
                status_code=422,
                detail=f"Only locked call sheets can be marked sent (current: '{cs.cs_status}').",
            )
        cs.cs_status = "sent"
        cs.sent_at = datetime.now(timezone.utc)
        self._log_cs_event(db, cs, "sent")
        db.commit()
        db.refresh(cs)
        return cs

    # ------------------------------------------------------------------ #
    # END PHASE 25B / 25C ENGINE                                          #
    # ------------------------------------------------------------------ #

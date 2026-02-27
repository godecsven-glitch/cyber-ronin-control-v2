"""Async Call Sheet Service — CRUD + readiness calculation.

This module provides async versions of CallSheetService methods.
Use this for I/O-bound operations in async route handlers.

Migration pattern:
    # Sync (existing)
    from backend.services.call_sheet_service import CallSheetService
    service = CallSheetService()
    call_sheet = service.get(db, call_sheet_id)
    
    # Async (new)
    from backend.services.call_sheet_service_async import AsyncCallSheetService
    service = AsyncCallSheetService()
    call_sheet = await service.get(db, call_sheet_id)

The service methods are intentionally parallel to the sync versions
for easy migration — just add `await` and use AsyncSession.
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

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


class AsyncCallSheetService:
    """
    Async service for all call sheet operations.

    Handles:
    - Creation and retrieval
    - Sub-entity CRUD (crew, equipment, risk, location, budget)
    - Readiness score calculation
    - Snapshot creation on publish

    Usage:
        service = AsyncCallSheetService()
        async with AsyncSessionLocal() as db:
            call_sheet = await service.create(db, "prod-1", "day-1")
    """

    def __init__(
        self,
        readiness_engine: ReadinessEngine | None = None,
    ):
        self._readiness_engine = readiness_engine or ReadinessEngine(ValidationEngine())

    # ------------------------------------------------------------------ #
    # CORE CRUD                                                           #
    # ------------------------------------------------------------------ #

    async def create(
        self,
        db: AsyncSession,
        production_id: str,
        shooting_day_id: str,
    ) -> CallSheet:
        """Create a new call sheet."""
        call_sheet = CallSheet(
            production_id=production_id,
            shooting_day_id=shooting_day_id,
        )
        db.add(call_sheet)
        await db.commit()
        await db.refresh(call_sheet)
        return call_sheet

    async def get(self, db: AsyncSession, call_sheet_id: uuid.UUID) -> CallSheet | None:
        """Get a call sheet by ID. Returns None if not found."""
        result = await db.execute(
            select(CallSheet).where(CallSheet.id == call_sheet_id)
        )
        return result.scalar_one_or_none()

    async def get_or_404(self, db: AsyncSession, call_sheet_id: uuid.UUID) -> CallSheet:
        """Get a call sheet by ID. Raises ValueError if not found."""
        call_sheet = await self.get(db, call_sheet_id)
        if call_sheet is None:
            raise ValueError(f"CallSheet {call_sheet_id} not found")
        return call_sheet

    # ------------------------------------------------------------------ #
    # READINESS                                                           #
    # ------------------------------------------------------------------ #

    async def calculate_readiness(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> ReadinessResult:
        """
        Calculate and persist the readiness score.

        Note: The ReadinessEngine itself may use sync operations internally.
        This method handles the async DB operations around it.

        Stores result in call_sheet.readiness_snapshot (JSONB).
        Returns full ReadinessResult with all sub-scores.
        """
        # For now, we calculate readiness in a sync manner
        # Future: Make ReadinessEngine fully async
        call_sheet = await self.get_or_404(db, call_sheet_id)
        
        # Run readiness calculation (may be CPU-bound)
        result = self._readiness_engine.calculate_sync(call_sheet)

        call_sheet.readiness_snapshot = result.to_dict()
        await db.commit()

        return result

    # ------------------------------------------------------------------ #
    # SNAPSHOT (publish)                                                   #
    # ------------------------------------------------------------------ #

    async def publish(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> CallSheetSnapshot:
        """
        Publish a call sheet: compute readiness, create immutable snapshot.

        Increments version on the call sheet.
        Returns the created snapshot.
        """
        from backend.services import audit_service
        
        # Recalculate before publishing — enforce hard readiness gate
        call_sheet = await self.get_or_404(db, call_sheet_id)
        result = self._readiness_engine.calculate_sync(call_sheet)
        
        if not result.is_ready:
            raise ReadinessThresholdError(result.readiness_score, READINESS_THRESHOLD)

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
        if call_sheet.org_id is not None:
            state = (
                "GREEN" if result.readiness_score >= 75
                else "YELLOW" if result.readiness_score >= 50
                else "RED"
            )
            await audit_service.log_event_async(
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

        await db.commit()
        await db.refresh(snapshot)
        return snapshot

    async def get_snapshots(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> list[CallSheetSnapshot]:
        """Return all snapshots for a call sheet, newest first."""
        await self.get_or_404(db, call_sheet_id)  # 404 guard
        
        result = await db.execute(
            select(CallSheetSnapshot)
            .where(CallSheetSnapshot.call_sheet_id == call_sheet_id)
            .order_by(CallSheetSnapshot.created_at.desc())
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------ #
    # SUB-ENTITY CRUD                                                      #
    # ------------------------------------------------------------------ #

    async def add_crew(
        self,
        db: AsyncSession,
        call_sheet_id: uuid.UUID,
        name: str,
        role: str,
        department: str,
        is_department_head: bool = False,
        contract_signed: bool = False,
    ) -> CrewMember:
        """Add a crew member to a call sheet."""
        await self.get_or_404(db, call_sheet_id)
        member = CrewMember(
            call_sheet_id=call_sheet_id,
            name=name,
            role=role,
            department=department,
            is_department_head=is_department_head,
            contract_signed=contract_signed,
        )
        db.add(member)
        await db.commit()
        await db.refresh(member)
        return member

    async def add_equipment(
        self,
        db: AsyncSession,
        call_sheet_id: uuid.UUID,
        name: str,
        category: str | None = None,
        assigned: bool = False,
        conflict_flag: bool = False,
    ) -> Equipment:
        """Add an equipment item to a call sheet."""
        await self.get_or_404(db, call_sheet_id)
        item = Equipment(
            call_sheet_id=call_sheet_id,
            name=name,
            category=category,
            assigned=assigned,
            conflict_flag=conflict_flag,
        )
        db.add(item)
        await db.commit()
        await db.refresh(item)
        return item

    async def add_risk(
        self,
        db: AsyncSession,
        call_sheet_id: uuid.UUID,
        description: str,
        severity: str,
        status: str = "open",
    ) -> Risk:
        """Add a risk to a call sheet."""
        await self.get_or_404(db, call_sheet_id)
        risk = Risk(
            call_sheet_id=call_sheet_id,
            description=description,
            severity=severity,
            status=status,
        )
        db.add(risk)
        await db.commit()
        await db.refresh(risk)
        return risk

    async def set_location(
        self,
        db: AsyncSession,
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
        call_sheet = await self.get_or_404(db, call_sheet_id)

        # Check if location exists and delete it
        if call_sheet.location:
            await db.delete(call_sheet.location)
            await db.flush()

        location = Location(
            call_sheet_id=call_sheet_id,
            name=name,
            permit_status=permit_status,
            insurance_verified=insurance_verified,
            compliance_status=compliance_status,
        )
        db.add(location)
        await db.commit()
        await db.refresh(location)
        return location

    async def set_budget(
        self,
        db: AsyncSession,
        call_sheet_id: uuid.UUID,
        budget_total: Decimal,
        budget_spent: Decimal,
    ) -> CallSheet:
        """Set or update the budget on a call sheet."""
        call_sheet = await self.get_or_404(db, call_sheet_id)
        call_sheet.budget_total = budget_total
        call_sheet.budget_spent = budget_spent
        await db.commit()
        await db.refresh(call_sheet)
        return call_sheet

    # ------------------------------------------------------------------ #
    # PHASE 25B — ENGINE: generate / lock / duplicate / mark_sent         #
    # ------------------------------------------------------------------ #

    @staticmethod
    async def _log_cs_event(
        db: AsyncSession,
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
        """Serialise a call sheet's live state into a plain dict snapshot."""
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

    async def generate_for_project(
        self,
        db: AsyncSession,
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
        from backend.services.project_service_async import _enforce_plan_limits_async
        
        await _enforce_plan_limits_async(db, org_id)

        # Check project exists
        result = await db.execute(
            select(Project).where(
                Project.id == project_id,
                Project.org_id == org_id
            )
        )
        project = result.scalar_one_or_none()
        if project is None:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="Project not found."
            )

        # Check milestone exists
        result = await db.execute(
            select(ProjectMilestone).where(
                ProjectMilestone.id == milestone_id,
                ProjectMilestone.project_id == project_id,
            )
        )
        milestone = result.scalar_one_or_none()
        if milestone is None:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="Milestone not found on this project."
            )

        # Determine next version number within this project
        result = await db.execute(
            select(func.max(CallSheet.version)).where(
                CallSheet.project_id == project_id
            )
        )
        max_version = result.scalar()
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
        await db.flush()  # get cs.id before logging event
        await self._log_cs_event(db, cs, "generated")
        await db.commit()
        await db.refresh(cs)
        return cs

    async def lock_call_sheet(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> CallSheet:
        """Freeze a draft call sheet. Locked sheets cannot be edited.

        Raises HTTPException 409 if already locked/sent.
        """
        from fastapi import HTTPException, status as http_status

        cs = await self.get_or_404(db, call_sheet_id)
        if cs.cs_status in ("locked", "sent"):
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail=f"Call sheet is already '{cs.cs_status}'.",
            )
        cs.cs_status = "locked"
        cs.locked_at = datetime.now(timezone.utc)
        cs.frozen_payload = self._build_frozen_payload(cs)
        await self._log_cs_event(db, cs, "locked")
        await db.commit()
        await db.refresh(cs)
        return cs

    async def duplicate_call_sheet(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> CallSheet:
        """Create a new draft revision from any existing call sheet.

        Copies project/milestone/shoot_date; increments version within the project.
        Source sheet may be locked or sent — duplicate is always draft.
        """
        from fastapi import HTTPException, status as http_status

        src = await self.get_or_404(db, call_sheet_id)
        if src.project_id is None:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="Only project-linked call sheets can be duplicated via this endpoint.",
            )

        result = await db.execute(
            select(func.max(CallSheet.version)).where(
                CallSheet.project_id == src.project_id
            )
        )
        max_version = result.scalar()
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
        await db.flush()  # get new_cs.id before logging event
        await self._log_cs_event(db, new_cs, "duplicated")
        await db.commit()
        await db.refresh(new_cs)
        return new_cs

    async def mark_sent(
        self, db: AsyncSession, call_sheet_id: uuid.UUID
    ) -> CallSheet:
        """Mark a locked call sheet as sent.

        Raises HTTPException 422 if not locked.
        """
        from fastapi import HTTPException, status as http_status

        cs = await self.get_or_404(db, call_sheet_id)
        if cs.cs_status != "locked":
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Only locked call sheets can be marked sent (current: '{cs.cs_status}').",
            )
        cs.cs_status = "sent"
        cs.sent_at = datetime.now(timezone.utc)
        await self._log_cs_event(db, cs, "sent")
        await db.commit()
        await db.refresh(cs)
        return cs

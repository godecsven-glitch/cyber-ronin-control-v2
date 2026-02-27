"""Tests for Phase 25C — Production Hardening.

Coverage (26 tests):

frozen_payload:
  1.  _build_frozen_payload returns dict with required keys
  2.  _build_frozen_payload stores version correctly
  3.  lock_call_sheet writes frozen_payload (not None after lock)
  4.  lock_call_sheet frozen_payload contains production_id

Event logging:
  5.  generate_for_project emits CallSheetEvent with event_type='generated'
  6.  lock_call_sheet emits CallSheetEvent with event_type='locked'
  7.  duplicate_call_sheet emits CallSheetEvent with event_type='duplicated'
  8.  mark_sent emits CallSheetEvent with event_type='sent'
  9.  event carries org_id from call sheet

Plan enforcement — _enforce_plan_limits unit tests:
  10. returns None when org not found
  11. raises TrialExpiredError when trial expired
  12. does not raise when trial not yet expired
  13. raises PlanLimitExceededError when starter at cap (3)
  14. does not raise when starter is under cap
  15. does not raise for studio plan (no cap enforced)
  16. does not raise for enterprise plan
  17. does not raise when plan_type is None (legacy org)

Plan enforcement integration:
  18. create_project raises PlanLimitExceededError for starter at cap
  19. generate_for_project propagates TrialExpiredError

PDF rendering with frozen_payload:
  20. render_call_sheet_html uses frozen_payload.production_id for locked sheet
  21. render_call_sheet_html uses frozen_payload.production_id for sent sheet
  22. render_call_sheet_html uses live production_id for draft sheet
  23. render_call_sheet_html uses live data when frozen_payload is None on locked sheet
  24. doc_status set to cs_status in rendered context
  25. version_display includes [LOCKED] label for locked sheets
  26. _build_frozen_payload captures html_content
"""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, call, patch

import pytest
from fastapi import HTTPException

from backend.services.call_sheet_service import CallSheetService
from backend.services.pdf_service import render_call_sheet_html
from backend.services.project_service import _enforce_plan_limits
from core.exceptions import PlanLimitExceededError, TrialExpiredError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_db():
    return MagicMock()


def _make_cs(
    org_id=None,
    project_id=None,
    version=1,
    cs_status="draft",
    frozen_payload=None,
    production_id="Ronin Campaign v1",
    shooting_day_id="Day 1",
    html_content=None,
):
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id or uuid.uuid4()
    cs.project_id = project_id or uuid.uuid4()
    cs.version = version
    cs.cs_status = cs_status
    cs.frozen_payload = frozen_payload
    cs.production_id = production_id
    cs.shooting_day_id = shooting_day_id
    cs.shoot_date = "2026-03-01"
    cs.html_content = html_content
    cs.locked_at = None
    cs.sent_at = None
    cs.pdf_path = None
    cs.generated_at = datetime.now(timezone.utc)
    cs.readiness_snapshot = None
    cs.budget_total = None
    cs.budget_spent = None
    cs.override_flag = False
    cs.override_reason = None
    cs.location = None
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    return cs


def _make_org(
    plan_type="starter",
    plan_status="active",
    trial_ends_at=None,
):
    org = MagicMock()
    org.id = uuid.uuid4()
    org.plan_type = plan_type
    org.plan_status = plan_status
    org.trial_ends_at = trial_ends_at
    return org


_svc = CallSheetService.__new__(CallSheetService)


def _db_with_org(org):
    """Return a mock DB whose Organization query returns `org`."""
    db = _make_db()
    org_q = MagicMock()
    org_q.filter.return_value.first.return_value = org
    db.query.return_value = org_q
    return db


def _db_with_org_and_project_count(org, active_count: int):
    """Return a mock DB for plan limit tests that also handles the Project count query."""
    from database.models import Organization, Project

    db = _make_db()

    def _q(model):
        q = MagicMock()
        if model is Organization:
            q.filter.return_value.first.return_value = org
        else:
            # Project count query
            q.filter.return_value.count.return_value = active_count
        return q

    db.query.side_effect = _q
    return db


# ---------------------------------------------------------------------------
# 1. _build_frozen_payload returns dict with required keys
# ---------------------------------------------------------------------------

def test_build_frozen_payload_has_required_keys():
    cs = _make_cs()
    payload = CallSheetService._build_frozen_payload(cs)

    required = {
        "call_sheet_id", "org_id", "project_id", "production_id",
        "shooting_day_id", "shoot_date", "version", "cs_status",
        "generated_from_milestone_id", "html_content", "locked_at",
    }
    assert required.issubset(payload.keys())


# ---------------------------------------------------------------------------
# 2. _build_frozen_payload stores version correctly
# ---------------------------------------------------------------------------

def test_build_frozen_payload_version():
    cs = _make_cs(version=7)
    payload = CallSheetService._build_frozen_payload(cs)
    assert payload["version"] == 7


# ---------------------------------------------------------------------------
# 3. lock_call_sheet writes frozen_payload (not None after lock)
# ---------------------------------------------------------------------------

def test_lock_writes_frozen_payload():
    db = _make_db()
    cs = _make_cs(cs_status="draft")
    db.get.return_value = cs

    _svc.lock_call_sheet(db, cs.id)

    assert cs.frozen_payload is not None
    assert isinstance(cs.frozen_payload, dict)


# ---------------------------------------------------------------------------
# 4. lock_call_sheet frozen_payload contains production_id
# ---------------------------------------------------------------------------

def test_lock_frozen_payload_contains_production_id():
    db = _make_db()
    cs = _make_cs(cs_status="draft", production_id="Omega Sport 2026")
    db.get.return_value = cs

    _svc.lock_call_sheet(db, cs.id)

    assert cs.frozen_payload["production_id"] == "Omega Sport 2026"


# ---------------------------------------------------------------------------
# 5. generate_for_project emits CallSheetEvent with event_type='generated'
# ---------------------------------------------------------------------------

def test_generate_emits_generated_event():
    from database.models import CallSheetEvent, Project, ProjectMilestone

    db = _make_db()
    org_id = uuid.uuid4()
    project = MagicMock()
    project.id = uuid.uuid4()
    project.org_id = org_id
    project.name = "Test Project"

    milestone = MagicMock()
    milestone.id = uuid.uuid4()
    milestone.project_id = project.id

    def _q(model):
        q = MagicMock()
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        else:
            # Organization (returns truthy non-trialing mock) and CallSheet max(version)
            q.filter.return_value.first.return_value = MagicMock(
                plan_status="active", plan_type="studio", trial_ends_at=None
            )
            q.filter.return_value.scalar.return_value = None
        return q

    db.query.side_effect = _q

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        cs_obj = _make_cs(org_id=org_id, project_id=project.id)
        cs_obj.id = uuid.uuid4()
        MockCS.return_value = cs_obj

        _svc.generate_for_project(
            db, org_id=org_id, project_id=project.id,
            milestone_id=milestone.id, shoot_date="2026-03-01",
        )

    # db.add should have been called with a CallSheetEvent
    added_types = [type(c.args[0]).__name__ for c in db.add.call_args_list]
    assert "CallSheetEvent" in added_types


# ---------------------------------------------------------------------------
# 6. lock_call_sheet emits CallSheetEvent with event_type='locked'
# ---------------------------------------------------------------------------

def test_lock_emits_locked_event():
    from database.models import CallSheetEvent

    db = _make_db()
    cs = _make_cs(cs_status="draft")
    db.get.return_value = cs

    _svc.lock_call_sheet(db, cs.id)

    events = [
        c.args[0] for c in db.add.call_args_list
        if isinstance(c.args[0], CallSheetEvent)
    ]
    assert len(events) == 1
    assert events[0].event_type == "locked"


# ---------------------------------------------------------------------------
# 7. duplicate_call_sheet emits CallSheetEvent with event_type='duplicated'
# ---------------------------------------------------------------------------

def test_duplicate_emits_duplicated_event():
    from database.models import CallSheetEvent

    db = _make_db()
    project_id = uuid.uuid4()
    src = _make_cs(project_id=project_id, version=1, cs_status="locked")
    db.get.return_value = src

    def _q(model):
        q = MagicMock()
        q.filter.return_value.scalar.return_value = 1
        return q

    db.query.side_effect = _q

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        new_cs = _make_cs(org_id=src.org_id, project_id=project_id, version=2)
        new_cs.id = uuid.uuid4()
        MockCS.return_value = new_cs

        _svc.duplicate_call_sheet(db, src.id)

    events = [
        c.args[0] for c in db.add.call_args_list
        if isinstance(c.args[0], CallSheetEvent)
    ]
    assert len(events) == 1
    assert events[0].event_type == "duplicated"


# ---------------------------------------------------------------------------
# 8. mark_sent emits CallSheetEvent with event_type='sent'
# ---------------------------------------------------------------------------

def test_mark_sent_emits_sent_event():
    from database.models import CallSheetEvent

    db = _make_db()
    cs = _make_cs(cs_status="locked")
    db.get.return_value = cs

    _svc.mark_sent(db, cs.id)

    events = [
        c.args[0] for c in db.add.call_args_list
        if isinstance(c.args[0], CallSheetEvent)
    ]
    assert len(events) == 1
    assert events[0].event_type == "sent"


# ---------------------------------------------------------------------------
# 9. event carries org_id from call sheet
# ---------------------------------------------------------------------------

def test_lock_event_carries_org_id():
    from database.models import CallSheetEvent

    db = _make_db()
    org_id = uuid.uuid4()
    cs = _make_cs(org_id=org_id, cs_status="draft")
    db.get.return_value = cs

    _svc.lock_call_sheet(db, cs.id)

    events = [
        c.args[0] for c in db.add.call_args_list
        if isinstance(c.args[0], CallSheetEvent)
    ]
    assert events[0].org_id == org_id


# ---------------------------------------------------------------------------
# 10. _enforce_plan_limits returns when org not found
# ---------------------------------------------------------------------------

def test_plan_limits_no_op_when_org_not_found():
    db = _make_db()
    org_q = MagicMock()
    org_q.filter.return_value.first.return_value = None
    db.query.return_value = org_q

    # Should not raise
    _enforce_plan_limits(db, uuid.uuid4())


# ---------------------------------------------------------------------------
# 11. _enforce_plan_limits raises TrialExpiredError when trial expired
# ---------------------------------------------------------------------------

def test_plan_limits_raises_trial_expired():
    expired = datetime.now(timezone.utc) - timedelta(days=1)
    org = _make_org(plan_type="starter", plan_status="trialing", trial_ends_at=expired)
    db = _db_with_org(org)

    with pytest.raises(TrialExpiredError):
        _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 12. _enforce_plan_limits does not raise when trial not yet expired
# ---------------------------------------------------------------------------

def test_plan_limits_no_raise_trial_not_expired():
    future = datetime.now(timezone.utc) + timedelta(days=30)
    org = _make_org(plan_type="starter", plan_status="trialing", trial_ends_at=future)
    db = _db_with_org_and_project_count(org, active_count=0)

    # Should not raise
    _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 13. _enforce_plan_limits raises PlanLimitExceededError when starter at cap
# ---------------------------------------------------------------------------

def test_plan_limits_raises_at_starter_cap():
    org = _make_org(plan_type="starter", plan_status="active")
    db = _db_with_org_and_project_count(org, active_count=3)

    with pytest.raises(PlanLimitExceededError) as exc:
        _enforce_plan_limits(db, org.id)
    assert exc.value.status_code == 402


# ---------------------------------------------------------------------------
# 14. _enforce_plan_limits does not raise when starter under cap
# ---------------------------------------------------------------------------

def test_plan_limits_no_raise_starter_under_cap():
    org = _make_org(plan_type="starter", plan_status="active")
    db = _db_with_org_and_project_count(org, active_count=2)

    # Should not raise
    _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 15. _enforce_plan_limits does not raise for studio plan
# ---------------------------------------------------------------------------

def test_plan_limits_no_raise_studio():
    org = _make_org(plan_type="studio", plan_status="active")
    db = _db_with_org(org)

    # Should not raise regardless of project count
    _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 16. _enforce_plan_limits does not raise for enterprise plan
# ---------------------------------------------------------------------------

def test_plan_limits_no_raise_enterprise():
    org = _make_org(plan_type="enterprise", plan_status="active")
    db = _db_with_org(org)

    _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 17. _enforce_plan_limits does not raise when plan_type is None
# ---------------------------------------------------------------------------

def test_plan_limits_no_raise_legacy_org():
    org = _make_org(plan_type=None, plan_status=None)
    db = _db_with_org(org)

    _enforce_plan_limits(db, org.id)


# ---------------------------------------------------------------------------
# 18. create_project raises PlanLimitExceededError for starter at cap
# ---------------------------------------------------------------------------

def test_create_project_raises_at_starter_cap():
    from backend.services.project_service import create_project
    from database.models import Organization, Project

    org_id = uuid.uuid4()
    actor_id = uuid.uuid4()
    org = _make_org(plan_type="starter", plan_status="active")
    org.id = org_id

    db = _make_db()

    def _q(model):
        q = MagicMock()
        if model is Organization:
            q.filter.return_value.first.return_value = org
        else:
            # Project count at cap
            q.filter.return_value.count.return_value = 3
        return q

    db.query.side_effect = _q

    with pytest.raises(PlanLimitExceededError):
        create_project(
            db, org_id=org_id, actor_id=actor_id,
            name="Blocked Project", production_type="commercial", scale="mid",
        )


# ---------------------------------------------------------------------------
# 19. generate_for_project propagates TrialExpiredError
# ---------------------------------------------------------------------------

def test_generate_propagates_trial_expired():
    from database.models import Organization, Project, ProjectMilestone

    org_id = uuid.uuid4()
    expired = datetime.now(timezone.utc) - timedelta(hours=1)
    org = _make_org(plan_type="starter", plan_status="trialing", trial_ends_at=expired)
    org.id = org_id

    db = _make_db()

    def _q(model):
        q = MagicMock()
        if model is Organization:
            q.filter.return_value.first.return_value = org
        return q

    db.query.side_effect = _q

    with pytest.raises(TrialExpiredError):
        _svc.generate_for_project(
            db, org_id=org_id, project_id=uuid.uuid4(),
            milestone_id=uuid.uuid4(), shoot_date="2026-03-01",
        )


# ---------------------------------------------------------------------------
# PDF frozen_payload rendering helpers
# ---------------------------------------------------------------------------

def _make_html_cs(cs_status="draft", frozen_payload=None, production_id="Live Production"):
    """Minimal call sheet object for render_call_sheet_html."""
    cs = MagicMock()
    cs.cs_status = cs_status
    cs.frozen_payload = frozen_payload
    cs.production_id = production_id
    cs.shooting_day_id = "Day 1"
    cs.version = 1
    cs.html_content = None
    cs.generated_at = None
    cs.budget_total = None
    cs.budget_spent = None
    cs.override_flag = False
    cs.override_reason = None
    cs.readiness_snapshot = None
    cs.location = None
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    return cs


# ---------------------------------------------------------------------------
# 20. render_call_sheet_html uses frozen_payload.production_id for locked sheet
# ---------------------------------------------------------------------------

def test_pdf_uses_frozen_production_id_for_locked():
    frozen = {
        "production_id": "Frozen Production Name",
        "shooting_day_id": "Day 1",
        "version": 2,
        "cs_status": "locked",
        "html_content": None,
    }
    cs = _make_html_cs(cs_status="locked", frozen_payload=frozen,
                        production_id="Live Production Name")

    html = render_call_sheet_html(cs)

    assert "Frozen Production Name" in html
    assert "Live Production Name" not in html


# ---------------------------------------------------------------------------
# 21. render_call_sheet_html uses frozen_payload.production_id for sent sheet
# ---------------------------------------------------------------------------

def test_pdf_uses_frozen_production_id_for_sent():
    frozen = {
        "production_id": "Frozen Sent Production",
        "shooting_day_id": "Day 2",
        "version": 3,
        "cs_status": "sent",
        "html_content": None,
    }
    cs = _make_html_cs(cs_status="sent", frozen_payload=frozen,
                        production_id="Live Sent Production")

    html = render_call_sheet_html(cs)

    assert "Frozen Sent Production" in html
    assert "Live Sent Production" not in html


# ---------------------------------------------------------------------------
# 22. render_call_sheet_html uses live production_id for draft sheet
# ---------------------------------------------------------------------------

def test_pdf_uses_live_production_id_for_draft():
    cs = _make_html_cs(cs_status="draft", frozen_payload=None,
                        production_id="Live Draft Production")

    html = render_call_sheet_html(cs)

    assert "Live Draft Production" in html


# ---------------------------------------------------------------------------
# 23. render_call_sheet_html uses live data when frozen_payload is None on locked
# ---------------------------------------------------------------------------

def test_pdf_uses_live_data_when_frozen_is_none_for_locked():
    cs = _make_html_cs(cs_status="locked", frozen_payload=None,
                        production_id="Live Locked Production")

    html = render_call_sheet_html(cs)

    assert "Live Locked Production" in html


# ---------------------------------------------------------------------------
# 24. doc_status set to cs_status in rendered context (banner)
# ---------------------------------------------------------------------------

def test_pdf_locked_banner_present_for_locked_sheet():
    frozen = {
        "production_id": "Banner Test",
        "shooting_day_id": "Day 1",
        "version": 1,
        "cs_status": "locked",
        "html_content": None,
    }
    cs = _make_html_cs(cs_status="locked", frozen_payload=frozen)

    html = render_call_sheet_html(cs)

    # The locked banner should appear
    assert "LOCKED VERSION" in html


# ---------------------------------------------------------------------------
# 25. version_display includes [LOCKED] label for locked sheets
# ---------------------------------------------------------------------------

def test_pdf_version_display_includes_locked():
    frozen = {
        "production_id": "Version Test",
        "shooting_day_id": "Day 1",
        "version": 4,
        "cs_status": "locked",
        "html_content": None,
    }
    cs = _make_html_cs(cs_status="locked", frozen_payload=frozen)
    cs.version = 4

    html = render_call_sheet_html(cs)

    assert "LOCKED" in html
    assert "v4" in html


# ---------------------------------------------------------------------------
# 26. _build_frozen_payload captures html_content
# ---------------------------------------------------------------------------

def test_build_frozen_payload_captures_html_content():
    cs = _make_cs(html_content="Scene 1: exterior wide shot")
    payload = CallSheetService._build_frozen_payload(cs)
    assert payload["html_content"] == "Scene 1: exterior wide shot"

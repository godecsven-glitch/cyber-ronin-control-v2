"""Tests for Phase 25A — Project Foundation Layer.

Coverage (22 tests):

Service unit tests (mocked DB):
  1.  create_project returns Project with 8 phases
  2.  auto_phase_commercial — all 8 phases planned
  3.  auto_phase_digital_only — pre_production and production not_required
  4.  auto_phase_social_content — legal not_required
  5.  finance_always_planned — all 8 types have finance=planned
  6.  delivery_always_planned — all 8 types have delivery=planned
  7.  archive_always_planned — all 8 types have archive=planned
  8.  get_project_not_found → 404
  9.  update_project_status_emits_audit
  10. close_project_sets_status_closed
  11. update_phase_not_found → 404
  12. add_milestone_returns_milestone
  13. milestone_with_dependency_valid
  14. complete_milestone_sets_completed_at
  15. uncomplete_milestone_clears_completed_at
  16. delete_milestone_not_found → 404
  17. link_call_sheet_emits_audit
  18. link_call_sheet_not_found → 404

Route tests (TestClient with mocked service):
  19. POST /orgs/{org_id}/projects → 201
  20. GET  /orgs/{org_id}/projects → 200 list
  21. cross_org_create_rejected_403
  22. cross_org_get_rejected_403

All service tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import date, datetime, timezone
from unittest.mock import MagicMock, call, patch

import pytest
from fastapi import HTTPException

from backend.services import project_service
from backend.services.project_service import _AUTO_PHASES, _PHASES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_project(
    production_type: str = "commercial",
    scale: str = "standard",
    status: str = "planning",
    org_id: uuid.UUID | None = None,
) -> MagicMock:
    p = MagicMock()
    p.id = uuid.uuid4()
    p.org_id = org_id or uuid.uuid4()
    p.name = "Test Project"
    p.production_type = production_type
    p.scale = scale
    p.status = status
    p.client_name = None
    p.internal_code = None
    p.client_ref_code = None
    p.producer_name = None
    p.production_manager = None
    p.executive_producer = None
    p.finance_lead = None
    p.start_date = None
    p.target_delivery_date = None
    p.estimated_duration_days = None
    p.budget_total = None
    p.currency = "USD"
    p.notes = None
    p.confidentiality_level = "internal"
    p.phases = []
    p.milestones = []
    p.created_at_utc = datetime.now(timezone.utc)
    p.updated_at_utc = None
    return p


def _make_phase(phase_name: str, phase_status: str = "planned") -> MagicMock:
    ph = MagicMock()
    ph.id = uuid.uuid4()
    ph.phase = phase_name
    ph.status = phase_status
    ph.start_date = None
    ph.end_date = None
    ph.owner = None
    ph.notes = None
    ph.updated_at_utc = None
    return ph


def _make_milestone(
    project_id: uuid.UUID | None = None,
    status: str = "not_started",
) -> MagicMock:
    m = MagicMock()
    m.id = uuid.uuid4()
    m.project_id = project_id or uuid.uuid4()
    m.title = "Script locked"
    m.phase = None
    m.due_date = None
    m.owner = None
    m.status = status
    m.depends_on_id = None
    m.notes = None
    m.completed_at_utc = None
    m.created_at_utc = datetime.now(timezone.utc)
    return m


def _make_db() -> MagicMock:
    return MagicMock()


# ---------------------------------------------------------------------------
# 1. create_project returns Project with 8 phases
# ---------------------------------------------------------------------------

def test_create_project_creates_8_phases():
    """create_project calls db.add for project + 8 ProjectPhase rows."""
    db = _make_db()
    org_id = uuid.uuid4()
    actor_id = uuid.uuid4()

    # db.flush() gives project.id; db.refresh() is a no-op
    project_obj = _make_project(org_id=org_id)

    # Intercept add calls to track what was added
    added = []
    db.add.side_effect = lambda obj: added.append(obj)

    with patch("backend.services.project_service.Project") as MockProject, \
         patch("backend.services.project_service.ProjectPhase") as MockPhase, \
         patch("backend.services.project_service.audit_service") as mock_audit:

        MockProject.return_value = project_obj
        # Each ProjectPhase() call returns a unique mock
        MockPhase.side_effect = lambda **kw: MagicMock(phase=kw["phase"], status=kw["status"])

        project_service.create_project(
            db, org_id, actor_id,
            name="Test Project",
            production_type="commercial",
            scale="standard",
        )

    # db.add called once for project + 8 for phases
    assert db.add.call_count == 9
    assert MockPhase.call_count == 8


# ---------------------------------------------------------------------------
# 2. auto_phase_commercial — all 8 phases planned
# ---------------------------------------------------------------------------

def test_auto_phase_commercial_all_planned():
    phases = _AUTO_PHASES["commercial"]
    assert all(v == "planned" for v in phases.values()), \
        f"Commercial should have all phases planned, got: {phases}"


# ---------------------------------------------------------------------------
# 3. auto_phase_digital_only — pre_production and production not_required
# ---------------------------------------------------------------------------

def test_auto_phase_digital_only_prod_not_required():
    phases = _AUTO_PHASES["digital_only"]
    assert phases["pre_production"] == "not_required"
    assert phases["production"] == "not_required"
    assert phases["development"] == "planned"
    assert phases["post_production"] == "planned"


# ---------------------------------------------------------------------------
# 4. auto_phase_social_content — legal not_required
# ---------------------------------------------------------------------------

def test_auto_phase_social_content_legal_not_required():
    phases = _AUTO_PHASES["social_content"]
    assert phases["legal"] == "not_required"
    assert phases["development"] == "not_required"
    # Core operational phases are planned
    assert phases["production"] == "planned"


# ---------------------------------------------------------------------------
# 5. finance_always_planned — all 8 types
# ---------------------------------------------------------------------------

def test_finance_always_planned_for_all_types():
    for prod_type, phases in _AUTO_PHASES.items():
        assert phases["finance"] == "planned", \
            f"finance must be 'planned' for {prod_type}, got {phases['finance']}"


# ---------------------------------------------------------------------------
# 6. delivery_always_planned — all 8 types
# ---------------------------------------------------------------------------

def test_delivery_always_planned_for_all_types():
    for prod_type, phases in _AUTO_PHASES.items():
        assert phases["delivery"] == "planned", \
            f"delivery must be 'planned' for {prod_type}, got {phases['delivery']}"


# ---------------------------------------------------------------------------
# 7. archive_always_planned — all 8 types
# ---------------------------------------------------------------------------

def test_archive_always_planned_for_all_types():
    for prod_type, phases in _AUTO_PHASES.items():
        assert phases["archive"] == "planned", \
            f"archive must be 'planned' for {prod_type}, got {phases['archive']}"


# ---------------------------------------------------------------------------
# 8. get_project_not_found → 404
# ---------------------------------------------------------------------------

def test_get_project_not_found_raises_404():
    db = _make_db()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        project_service.get_project(db, uuid.uuid4(), uuid.uuid4())

    assert exc_info.value.status_code == 404


# ---------------------------------------------------------------------------
# 9. update_project_status_emits_audit
# ---------------------------------------------------------------------------

def test_update_project_status_change_emits_audit():
    db = _make_db()
    org_id = uuid.uuid4()
    actor_id = uuid.uuid4()
    project = _make_project(status="planning", org_id=org_id)

    db.query.return_value.filter.return_value.first.return_value = project

    with patch("backend.services.project_service.audit_service") as mock_audit:
        project_service.update_project(db, org_id, actor_id, project.id, {"status": "active"})

    mock_audit.log_event.assert_called_once()
    call_kwargs = mock_audit.log_event.call_args
    assert call_kwargs[1]["action_type"] == "PROJECT_STATUS_CHANGED"


# ---------------------------------------------------------------------------
# 10. close_project_sets_status_closed
# ---------------------------------------------------------------------------

def test_close_project_sets_status_closed():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(status="active", org_id=org_id)
    db.query.return_value.filter.return_value.first.return_value = project

    with patch("backend.services.project_service.audit_service"):
        project_service.close_project(db, org_id, uuid.uuid4(), project.id)

    assert project.status == "closed"


# ---------------------------------------------------------------------------
# 11. update_phase_not_found → 404
# ---------------------------------------------------------------------------

def test_update_phase_not_found_raises_404():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)

    # First query (get_project) returns project; second query (phase) returns None
    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, ProjectPhase
        if model is Project:
            q.filter.return_value.first.return_value = project
        else:
            q.filter.return_value.first.return_value = None
        return q

    db.query.side_effect = query_side_effect

    with pytest.raises(HTTPException) as exc_info:
        project_service.update_phase(db, org_id, uuid.uuid4(), project.id, "legal", {"status": "active"})

    assert exc_info.value.status_code == 404


# ---------------------------------------------------------------------------
# 12. add_milestone_returns_milestone
# ---------------------------------------------------------------------------

def test_add_milestone_returns_milestone():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id)

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project
        if model is Project:
            q.filter.return_value.first.return_value = project
        else:
            q.filter.return_value.first.return_value = None  # no dep check
        return q

    db.query.side_effect = query_side_effect

    with patch("backend.services.project_service.ProjectMilestone") as MockMilestone:
        MockMilestone.return_value = milestone
        result = project_service.add_milestone(
            db, org_id, project.id,
            title="Script locked",
        )

    assert result is milestone
    db.add.assert_called_once_with(milestone)
    db.commit.assert_called()


# ---------------------------------------------------------------------------
# 13. milestone_with_dependency_valid
# ---------------------------------------------------------------------------

def test_milestone_with_dependency_validates_project():
    """depends_on_id belonging to a different project raises 400."""
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    dep_id = uuid.uuid4()

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            # Dependency not found → belongs to different project
            q.filter.return_value.first.return_value = None
        return q

    db.query.side_effect = query_side_effect

    with pytest.raises(HTTPException) as exc_info:
        project_service.add_milestone(
            db, org_id, project.id,
            title="M2",
            depends_on_id=dep_id,
        )

    assert exc_info.value.status_code == 400


# ---------------------------------------------------------------------------
# 14. complete_milestone_sets_completed_at
# ---------------------------------------------------------------------------

def test_complete_milestone_sets_completed_at():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id, status="in_progress")

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        return q

    db.query.side_effect = query_side_effect

    project_service.update_milestone(db, org_id, project.id, milestone.id, {"status": "complete"})

    assert milestone.completed_at_utc is not None


# ---------------------------------------------------------------------------
# 15. uncomplete_milestone_clears_completed_at
# ---------------------------------------------------------------------------

def test_uncomplete_milestone_clears_completed_at():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id, status="complete")
    milestone.completed_at_utc = datetime.now(timezone.utc)

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        return q

    db.query.side_effect = query_side_effect

    project_service.update_milestone(db, org_id, project.id, milestone.id, {"status": "in_progress"})

    assert milestone.completed_at_utc is None


# ---------------------------------------------------------------------------
# 16. delete_milestone_not_found → 404
# ---------------------------------------------------------------------------

def test_delete_milestone_not_found_raises_404():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = None
        return q

    db.query.side_effect = query_side_effect

    with pytest.raises(HTTPException) as exc_info:
        project_service.delete_milestone(db, org_id, project.id, uuid.uuid4())

    assert exc_info.value.status_code == 404


# ---------------------------------------------------------------------------
# 17. link_call_sheet_emits_audit
# ---------------------------------------------------------------------------

def test_link_call_sheet_emits_audit_event():
    db = _make_db()
    org_id = uuid.uuid4()
    actor_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id
    cs.project_id = None

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, CallSheet
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is CallSheet:
            q.filter.return_value.first.return_value = cs
        return q

    db.query.side_effect = query_side_effect

    with patch("backend.services.project_service.audit_service") as mock_audit:
        project_service.link_call_sheet(db, org_id, actor_id, project.id, cs.id)

    mock_audit.log_event.assert_called_once()
    assert mock_audit.log_event.call_args[1]["action_type"] == "CALL_SHEET_LINKED_TO_PROJECT"
    assert cs.project_id == project.id


# ---------------------------------------------------------------------------
# 18. link_call_sheet_not_found → 404
# ---------------------------------------------------------------------------

def test_link_call_sheet_not_found_raises_404():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)

    def query_side_effect(model):
        q = MagicMock()
        from database.models import Project, CallSheet
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is CallSheet:
            q.filter.return_value.first.return_value = None
        return q

    db.query.side_effect = query_side_effect

    with pytest.raises(HTTPException) as exc_info:
        project_service.link_call_sheet(db, org_id, uuid.uuid4(), project.id, uuid.uuid4())

    assert exc_info.value.status_code == 404


# ---------------------------------------------------------------------------
# Route tests — TestClient with mocked service + DB + auth
# ---------------------------------------------------------------------------

def _make_ctx(org_id: uuid.UUID):
    from core.auth import UserContext
    return UserContext(
        user_id=uuid.uuid4(),
        email="test@example.com",
        org_id=org_id,
        role="owner",
        tier="free",
    )


def _make_project_response(org_id: uuid.UUID):
    """Build a minimal ProjectResponse-compatible dict."""
    from api.models.project_schemas import ProjectResponse
    return ProjectResponse(
        id=uuid.uuid4(),
        org_id=org_id,
        name="Test Project",
        production_type="commercial",
        scale="standard",
        status="planning",
        client_name=None,
        internal_code=None,
        client_ref_code=None,
        producer_name=None,
        production_manager=None,
        executive_producer=None,
        finance_lead=None,
        start_date=None,
        target_delivery_date=None,
        estimated_duration_days=None,
        budget_total=None,
        currency="USD",
        notes=None,
        confidentiality_level="internal",
        phases=[],
        milestones=[],
        call_sheet_count=0,
        created_at_utc=datetime.now(timezone.utc),
        updated_at_utc=None,
    )


# ---------------------------------------------------------------------------
# 19. POST /orgs/{org_id}/projects → 201
# ---------------------------------------------------------------------------

def test_create_project_route_returns_201():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id = uuid.uuid4()
    ctx = _make_ctx(org_id)
    project_response = _make_project_response(org_id)

    db = _make_db()

    with patch("api.routes.projects.project_service.create_project") as mock_create, \
         patch("api.routes.projects._project_to_response") as mock_resp:

        mock_resp.return_value = project_response

        # _project_to_response is called inside create_project route;
        # mock create_project to return a mock project
        mock_project = MagicMock()
        mock_project.id = project_response.id
        mock_create.return_value = mock_project

        app.dependency_overrides[get_current_user] = lambda: ctx
        app.dependency_overrides[get_db] = lambda: db

        try:
            client = TestClient(app)
            resp = client.post(
                f"/orgs/{org_id}/projects",
                json={
                    "name": "Test Project",
                    "production_type": "commercial",
                    "scale": "standard",
                },
            )
        finally:
            app.dependency_overrides.pop(get_current_user, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 201
    mock_create.assert_called_once()


# ---------------------------------------------------------------------------
# 20. GET /orgs/{org_id}/projects → 200
# ---------------------------------------------------------------------------

def test_list_projects_route_returns_200():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db
    from api.models.project_schemas import ProjectListResponse, ProjectListItem

    org_id = uuid.uuid4()
    ctx = _make_ctx(org_id)
    db = _make_db()

    list_item = ProjectListItem(
        id=uuid.uuid4(),
        org_id=org_id,
        name="Project A",
        production_type="documentary",
        scale="large",
        status="active",
        client_name=None,
        producer_name=None,
        start_date=None,
        target_delivery_date=None,
        call_sheet_count=0,
        created_at_utc=datetime.now(timezone.utc),
    )
    expected = ProjectListResponse(items=[list_item], total=1)

    with patch("api.routes.projects.project_service.list_projects") as mock_list, \
         patch("api.routes.projects._project_to_list_item") as mock_item:

        mock_project = MagicMock()
        mock_list.return_value = ([mock_project], 1)
        mock_item.return_value = list_item

        app.dependency_overrides[get_current_user] = lambda: ctx
        app.dependency_overrides[get_db] = lambda: db

        try:
            client = TestClient(app)
            resp = client.get(f"/orgs/{org_id}/projects")
        finally:
            app.dependency_overrides.pop(get_current_user, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


# ---------------------------------------------------------------------------
# 21. Cross-org create rejected 403
# ---------------------------------------------------------------------------

def test_cross_org_create_rejected_403():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id = uuid.uuid4()
    other_org_id = uuid.uuid4()  # token claims a different org

    ctx = _make_ctx(other_org_id)  # ctx.org_id ≠ org_id in URL
    db = _make_db()

    app.dependency_overrides[get_current_user] = lambda: ctx
    app.dependency_overrides[get_db] = lambda: db

    try:
        client = TestClient(app)
        resp = client.post(
            f"/orgs/{org_id}/projects",
            json={
                "name": "Intrusion",
                "production_type": "commercial",
                "scale": "micro",
            },
        )
    finally:
        app.dependency_overrides.pop(get_current_user, None)
        app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# 22. Cross-org get rejected 403
# ---------------------------------------------------------------------------

def test_cross_org_get_rejected_403():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id = uuid.uuid4()
    other_org_id = uuid.uuid4()
    ctx = _make_ctx(other_org_id)
    db = _make_db()

    app.dependency_overrides[get_current_user] = lambda: ctx
    app.dependency_overrides[get_db] = lambda: db

    try:
        client = TestClient(app)
        resp = client.get(f"/orgs/{org_id}/projects/{uuid.uuid4()}")
    finally:
        app.dependency_overrides.pop(get_current_user, None)
        app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 403

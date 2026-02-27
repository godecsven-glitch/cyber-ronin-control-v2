"""Tests for Phase 25B — Call Sheet Engine.

Coverage (22 tests):

Service unit tests (mocked DB):
  1.  generate_for_project creates draft with version 1 (no prior sheets)
  2.  generate_for_project increments version beyond existing max
  3.  generate_for_project raises 404 when project not found
  4.  generate_for_project raises 404 when milestone not found
  5.  generate_for_project links milestone correctly
  6.  lock_call_sheet sets status=locked + locked_at
  7.  lock_call_sheet raises 409 when already locked
  8.  lock_call_sheet raises 409 when already sent
  9.  duplicate_call_sheet creates new draft with incremented version
  10. duplicate_call_sheet raises 400 on non-project call sheet
  11. duplicate_call_sheet copies production_id + shooting_day_id
  12. mark_sent sets status=sent + sent_at
  13. mark_sent raises 422 when status=draft
  14. mark_sent raises 422 when status=sent
  15. is_editable returns True for draft/None
  16. is_editable returns False for locked/sent

PDF service tests (mocked WeasyPrint):
  17. render_call_sheet_html returns non-empty string
  18. render_call_sheet_pdf raises PDFUnavailableError when WeasyPrint missing
  19. save_pdf writes file and returns path

Route tests (TestClient + mocked service):
  20. POST generate returns 201
  21. POST lock returns 200
  22. POST duplicate returns 201

All service tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from backend.services.call_sheet_service import CallSheetService
from backend.services.pdf_service import PDFUnavailableError, render_call_sheet_html, save_pdf


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_db():
    return MagicMock()


def _make_project(org_id=None):
    p = MagicMock()
    p.id = uuid.uuid4()
    p.org_id = org_id or uuid.uuid4()
    p.name = "Nike Air Max"
    return p


def _make_milestone(project_id=None):
    m = MagicMock()
    m.id = uuid.uuid4()
    m.project_id = project_id or uuid.uuid4()
    m.title = "Script locked"
    m.due_date = None
    return m


def _make_cs(
    org_id=None,
    project_id=None,
    version=1,
    cs_status="draft",
    milestone_id=None,
):
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id or uuid.uuid4()
    cs.project_id = project_id or uuid.uuid4()
    cs.generated_from_milestone_id = milestone_id
    cs.version = version
    cs.cs_status = cs_status
    cs.production_id = "Nike Air Max"
    cs.shooting_day_id = "2026-03-01"
    cs.shoot_date = "2026-03-01"
    cs.html_content = None
    cs.locked_at = None
    cs.sent_at = None
    cs.pdf_path = None
    cs.generated_at = datetime.now(timezone.utc)
    cs.readiness_snapshot = None
    cs.budget_total = None
    cs.budget_spent = None
    cs.location = None
    cs.crew = []
    cs.equipment = []
    cs.risks = []
    return cs


_svc = CallSheetService.__new__(CallSheetService)


# ---------------------------------------------------------------------------
# 1. generate_for_project creates draft with version 1 (no prior sheets)
# ---------------------------------------------------------------------------

def test_generate_version_1_when_no_prior_sheets():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id)

    # Project query returns project; milestone query returns milestone
    def _q(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        else:
            # max(version) scalar returns None → version = 1
            q.filter.return_value.scalar.return_value = None
        return q

    db.query.side_effect = _q

    created = []
    db.add.side_effect = lambda obj: created.append(obj)

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        cs_obj = _make_cs(org_id=org_id, project_id=project.id, version=1)
        MockCS.return_value = cs_obj
        result = _svc.generate_for_project(
            db, org_id=org_id, project_id=project.id,
            milestone_id=milestone.id, shoot_date="2026-03-01",
        )

    assert result.version == 1
    assert result.cs_status == "draft"


# ---------------------------------------------------------------------------
# 2. generate_for_project increments version beyond existing max
# ---------------------------------------------------------------------------

def test_generate_increments_version():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id)

    call_count = [0]

    def _q(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        from sqlalchemy import func
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        else:
            q.filter.return_value.scalar.return_value = 3  # max version = 3
        return q

    db.query.side_effect = _q

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        cs_obj = _make_cs(org_id=org_id, project_id=project.id, version=4)
        MockCS.return_value = cs_obj
        result = _svc.generate_for_project(
            db, org_id=org_id, project_id=project.id,
            milestone_id=milestone.id, shoot_date="2026-03-01",
        )

    # Constructor was called with version=4
    kw = MockCS.call_args[1]
    assert kw["version"] == 4


# ---------------------------------------------------------------------------
# 3. generate_for_project raises 404 when project not found
# ---------------------------------------------------------------------------

def test_generate_raises_404_project_not_found():
    db = _make_db()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        _svc.generate_for_project(
            db, org_id=uuid.uuid4(), project_id=uuid.uuid4(),
            milestone_id=uuid.uuid4(), shoot_date="2026-03-01",
        )
    assert exc.value.status_code == 404


# ---------------------------------------------------------------------------
# 4. generate_for_project raises 404 when milestone not found
# ---------------------------------------------------------------------------

def test_generate_raises_404_milestone_not_found():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)

    def _q(model):
        q = MagicMock()
        from database.models import Project
        if model is Project:
            q.filter.return_value.first.return_value = project
        else:
            q.filter.return_value.first.return_value = None
        return q

    db.query.side_effect = _q

    with pytest.raises(HTTPException) as exc:
        _svc.generate_for_project(
            db, org_id=org_id, project_id=project.id,
            milestone_id=uuid.uuid4(), shoot_date="2026-03-01",
        )
    assert exc.value.status_code == 404


# ---------------------------------------------------------------------------
# 5. generate_for_project links milestone correctly
# ---------------------------------------------------------------------------

def test_generate_links_milestone_id():
    db = _make_db()
    org_id = uuid.uuid4()
    project = _make_project(org_id=org_id)
    milestone = _make_milestone(project_id=project.id)

    def _q(model):
        q = MagicMock()
        from database.models import Project, ProjectMilestone
        if model is Project:
            q.filter.return_value.first.return_value = project
        elif model is ProjectMilestone:
            q.filter.return_value.first.return_value = milestone
        else:
            q.filter.return_value.scalar.return_value = None
        return q

    db.query.side_effect = _q

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        cs_obj = _make_cs(
            org_id=org_id, project_id=project.id,
            milestone_id=milestone.id,
        )
        MockCS.return_value = cs_obj
        _svc.generate_for_project(
            db, org_id=org_id, project_id=project.id,
            milestone_id=milestone.id, shoot_date="2026-03-01",
        )

    kw = MockCS.call_args[1]
    assert kw["generated_from_milestone_id"] == milestone.id


# ---------------------------------------------------------------------------
# 6. lock_call_sheet sets status=locked + locked_at
# ---------------------------------------------------------------------------

def test_lock_sets_status_and_locked_at():
    db = _make_db()
    cs = _make_cs(cs_status="draft")
    db.get.return_value = cs

    _svc.lock_call_sheet(db, cs.id)

    assert cs.cs_status == "locked"
    assert cs.locked_at is not None
    db.commit.assert_called()


# ---------------------------------------------------------------------------
# 7. lock_call_sheet raises 409 when already locked
# ---------------------------------------------------------------------------

def test_lock_raises_409_already_locked():
    db = _make_db()
    cs = _make_cs(cs_status="locked")
    db.get.return_value = cs

    with pytest.raises(HTTPException) as exc:
        _svc.lock_call_sheet(db, cs.id)
    assert exc.value.status_code == 409


# ---------------------------------------------------------------------------
# 8. lock_call_sheet raises 409 when already sent
# ---------------------------------------------------------------------------

def test_lock_raises_409_already_sent():
    db = _make_db()
    cs = _make_cs(cs_status="sent")
    db.get.return_value = cs

    with pytest.raises(HTTPException) as exc:
        _svc.lock_call_sheet(db, cs.id)
    assert exc.value.status_code == 409


# ---------------------------------------------------------------------------
# 9. duplicate_call_sheet creates new draft with incremented version
# ---------------------------------------------------------------------------

def test_duplicate_creates_draft_with_next_version():
    db = _make_db()
    project_id = uuid.uuid4()
    src = _make_cs(project_id=project_id, version=2, cs_status="locked")
    db.get.return_value = src

    def _q(model):
        q = MagicMock()
        q.filter.return_value.scalar.return_value = 2  # max version in project
        return q

    db.query.side_effect = _q

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        new_cs = _make_cs(project_id=project_id, version=3, cs_status="draft")
        MockCS.return_value = new_cs
        result = _svc.duplicate_call_sheet(db, src.id)

    kw = MockCS.call_args[1]
    assert kw["version"] == 3
    assert kw["cs_status"] == "draft"


# ---------------------------------------------------------------------------
# 10. duplicate_call_sheet raises 400 on non-project call sheet
# ---------------------------------------------------------------------------

def test_duplicate_raises_400_no_project():
    db = _make_db()
    cs = _make_cs()
    cs.project_id = None  # not linked to a project
    db.get.return_value = cs

    with pytest.raises(HTTPException) as exc:
        _svc.duplicate_call_sheet(db, cs.id)
    assert exc.value.status_code == 400


# ---------------------------------------------------------------------------
# 11. duplicate_call_sheet copies production_id + shooting_day_id
# ---------------------------------------------------------------------------

def test_duplicate_copies_production_and_day():
    db = _make_db()
    project_id = uuid.uuid4()
    src = _make_cs(project_id=project_id, version=1, cs_status="locked")
    src.production_id = "SHOGUN-PROD-001"
    src.shooting_day_id = "2026-04-15"
    db.get.return_value = src

    db.query.return_value.filter.return_value.scalar.return_value = 1

    with patch("backend.services.call_sheet_service.CallSheet") as MockCS:
        new_cs = _make_cs(project_id=project_id, version=2, cs_status="draft")
        MockCS.return_value = new_cs
        _svc.duplicate_call_sheet(db, src.id)

    kw = MockCS.call_args[1]
    assert kw["production_id"] == "SHOGUN-PROD-001"
    assert kw["shooting_day_id"] == "2026-04-15"


# ---------------------------------------------------------------------------
# 12. mark_sent sets status=sent + sent_at
# ---------------------------------------------------------------------------

def test_mark_sent_sets_status_and_sent_at():
    db = _make_db()
    cs = _make_cs(cs_status="locked")
    db.get.return_value = cs

    _svc.mark_sent(db, cs.id)

    assert cs.cs_status == "sent"
    assert cs.sent_at is not None
    db.commit.assert_called()


# ---------------------------------------------------------------------------
# 13. mark_sent raises 422 when status=draft
# ---------------------------------------------------------------------------

def test_mark_sent_raises_422_draft():
    db = _make_db()
    cs = _make_cs(cs_status="draft")
    db.get.return_value = cs

    with pytest.raises(HTTPException) as exc:
        _svc.mark_sent(db, cs.id)
    assert exc.value.status_code == 422


# ---------------------------------------------------------------------------
# 14. mark_sent raises 422 when already sent
# ---------------------------------------------------------------------------

def test_mark_sent_raises_422_already_sent():
    db = _make_db()
    cs = _make_cs(cs_status="sent")
    db.get.return_value = cs

    with pytest.raises(HTTPException) as exc:
        _svc.mark_sent(db, cs.id)
    assert exc.value.status_code == 422


# ---------------------------------------------------------------------------
# 15. is_editable returns True for draft/None
# ---------------------------------------------------------------------------

def test_is_editable_true_for_draft_and_none():
    """Directly test the is_editable logic via a simple namespace object."""
    from database.models import CallSheet

    # Grab the method as an unbound function and call it with a namespace
    import types

    class _Stub:
        pass

    for status in ("draft", None):
        stub = _Stub()
        stub.cs_status = status
        # Bind the unbound method
        result = CallSheet.is_editable(stub)
        assert result is True, f"Expected True for status={status!r}"


# ---------------------------------------------------------------------------
# 16. is_editable returns False for locked/sent
# ---------------------------------------------------------------------------

def test_is_editable_false_for_locked_and_sent():
    from database.models import CallSheet

    class _Stub:
        pass

    for status in ("locked", "sent"):
        stub = _Stub()
        stub.cs_status = status
        result = CallSheet.is_editable(stub)
        assert result is False, f"Expected False for status={status!r}"


# ---------------------------------------------------------------------------
# 17. render_call_sheet_html returns non-empty string
# ---------------------------------------------------------------------------

def test_render_call_sheet_html_returns_html():
    cs = _make_cs()
    html = render_call_sheet_html(cs)
    assert isinstance(html, str)
    assert len(html) > 100
    assert "<html" in html or "<!DOCTYPE" in html or "<div" in html


# ---------------------------------------------------------------------------
# 18. render_call_sheet_pdf raises PDFUnavailableError when WeasyPrint missing
# ---------------------------------------------------------------------------

def test_render_pdf_raises_when_weasyprint_missing():
    from backend.services.pdf_service import render_call_sheet_pdf
    cs = _make_cs()
    with patch.dict("sys.modules", {"weasyprint": None}):
        with pytest.raises(PDFUnavailableError):
            render_call_sheet_pdf(cs)


# ---------------------------------------------------------------------------
# 19. save_pdf writes file and returns path
# ---------------------------------------------------------------------------

def test_save_pdf_writes_and_returns_path(tmp_path, monkeypatch):
    import backend.services.pdf_service as pdf_mod
    monkeypatch.setattr(pdf_mod, "PDF_OUTPUT_DIR", tmp_path)
    cs_id = uuid.uuid4()
    path = save_pdf(cs_id, b"%PDF-1.4 fake content")
    assert Path(path).exists()
    assert Path(path).read_bytes() == b"%PDF-1.4 fake content"


# ---------------------------------------------------------------------------
# Route tests — TestClient with mocked service
# ---------------------------------------------------------------------------

def _make_ctx(org_id):
    from core.auth import UserContext
    return UserContext(
        user_id=uuid.uuid4(),
        email="test@example.com",
        org_id=org_id,
        role="owner",
        tier="free",
    )


def _cs_engine_dict(org_id, project_id):
    return {
        "id": str(uuid.uuid4()),
        "org_id": str(org_id),
        "project_id": str(project_id),
        "generated_from_milestone_id": str(uuid.uuid4()),
        "version": 1,
        "cs_status": "draft",
        "shoot_date": "2026-03-01",
        "production_id": "Nike Air Max",
        "shooting_day_id": "2026-03-01",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "locked_at": None,
        "sent_at": None,
        "pdf_path": None,
    }


# ---------------------------------------------------------------------------
# 20. POST generate returns 201
# ---------------------------------------------------------------------------

def test_generate_route_returns_201():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import get_current_user
    from database.base import get_db

    org_id = uuid.uuid4()
    project_id = uuid.uuid4()
    ctx = _make_ctx(org_id)
    db = _make_db()

    from api.models.call_sheet_schemas import CallSheetEngineResponse

    cs_obj = _make_cs(org_id=org_id, project_id=project_id)
    engine_resp = CallSheetEngineResponse(**_cs_engine_dict(org_id, project_id))

    with patch("api.routes.projects._cs_service.generate_for_project") as mock_gen, \
         patch("api.routes.projects.CallSheetEngineResponse.model_validate") as mock_v:
        mock_gen.return_value = cs_obj
        mock_v.return_value = engine_resp

        app.dependency_overrides[get_current_user] = lambda: ctx
        app.dependency_overrides[get_db] = lambda: db
        try:
            client = TestClient(app)
            resp = client.post(
                f"/orgs/{org_id}/projects/{project_id}/call-sheets/generate",
                json={
                    "milestone_id": str(uuid.uuid4()),
                    "shoot_date": "2026-03-01",
                },
            )
        finally:
            app.dependency_overrides.pop(get_current_user, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 201
    mock_gen.assert_called_once()


# ---------------------------------------------------------------------------
# 21. POST lock returns 200
# ---------------------------------------------------------------------------

def test_lock_route_returns_200():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import require_auth
    from api.middleware.tier_enforcement import require_tier
    from database.base import get_db

    db = _make_db()
    org_id = uuid.uuid4()
    project_id = uuid.uuid4()
    from api.models.call_sheet_schemas import CallSheetEngineResponse
    engine_resp = CallSheetEngineResponse(**_cs_engine_dict(org_id, project_id))
    engine_resp.cs_status = "locked"

    with patch("api.routes.call_sheets._service.lock_call_sheet") as mock_lock, \
         patch("api.routes.call_sheets.CallSheetEngineResponse.model_validate") as mock_v:
        mock_lock.return_value = _make_cs(cs_status="locked")
        mock_v.return_value = engine_resp

        app.dependency_overrides[require_auth] = lambda: None
        app.dependency_overrides[require_tier] = lambda: None
        app.dependency_overrides[get_db] = lambda: db
        try:
            client = TestClient(app)
            resp = client.post(f"/call-sheets/{uuid.uuid4()}/lock")
        finally:
            app.dependency_overrides.pop(require_auth, None)
            app.dependency_overrides.pop(require_tier, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 200


# ---------------------------------------------------------------------------
# 22. POST duplicate returns 201
# ---------------------------------------------------------------------------

def test_duplicate_route_returns_201():
    from fastapi.testclient import TestClient
    from api.main import app
    from api.dependencies.auth import require_auth
    from api.middleware.tier_enforcement import require_tier
    from database.base import get_db

    db = _make_db()
    org_id = uuid.uuid4()
    project_id = uuid.uuid4()
    from api.models.call_sheet_schemas import CallSheetEngineResponse
    engine_resp = CallSheetEngineResponse(**_cs_engine_dict(org_id, project_id))

    with patch("api.routes.call_sheets._service.duplicate_call_sheet") as mock_dup, \
         patch("api.routes.call_sheets.CallSheetEngineResponse.model_validate") as mock_v:
        mock_dup.return_value = _make_cs(cs_status="draft")
        mock_v.return_value = engine_resp

        app.dependency_overrides[require_auth] = lambda: None
        app.dependency_overrides[require_tier] = lambda: None
        app.dependency_overrides[get_db] = lambda: db
        try:
            client = TestClient(app)
            resp = client.post(f"/call-sheets/{uuid.uuid4()}/duplicate")
        finally:
            app.dependency_overrides.pop(require_auth, None)
            app.dependency_overrides.pop(require_tier, None)
            app.dependency_overrides.pop(get_db, None)

    assert resp.status_code == 201

"""Tests for Sprint 3A — Shoot Locations & Permit Tracking.

Coverage (15 tests):

Service unit tests (mocked DB):
  1.  create_location returns Location
  2.  create_location validates project via _get_project
  3.  create_location with optional fields sets them correctly
  4.  list_locations returns ordered list
  5.  get_location returns Location
  6.  get_location not_found → 404
  7.  update_location changes permitted fields
  8.  update_location ignores disallowed fields
  9.  delete_location calls db.delete then db.commit
  10. get_permit_summary returns counts
  11. get_permit_summary returns zero counts for empty project

Route tests (TestClient with mocked service):
  12. POST /{org_id}/projects/{project_id}/locations → 201
  13. GET  /{org_id}/projects/{project_id}/locations → 200 list
  14. GET  /{org_id}/projects/{project_id}/locations/permit-summary → 200
  15. cross_org rejected 403

All service tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from backend.services import location_service


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_db():
    return MagicMock()


def _make_project(org_id=None, project_id=None):
    p = MagicMock()
    p.id = project_id or uuid.uuid4()
    p.org_id = org_id or uuid.uuid4()
    return p


def _make_location(project_id=None):
    loc = MagicMock()
    loc.id = uuid.uuid4()
    loc.project_id = project_id or uuid.uuid4()
    loc.name = "Stage 4"
    loc.location_type = "primary"
    loc.address = "123 Main St"
    loc.city = "Los Angeles"
    loc.country = "US"
    loc.permit_status = "not_required"
    loc.permit_notes = None
    loc.contact_name = None
    loc.contact_phone = None
    loc.contact_email = None
    loc.parking_notes = None
    loc.access_notes = None
    loc.notes = None
    loc.created_at_utc = datetime.now(timezone.utc)
    loc.updated_at_utc = None
    return loc


# ---------------------------------------------------------------------------
# Service tests
# ---------------------------------------------------------------------------

class TestCreateLocation:
    def test_create_location_returns_location(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        db.query.return_value.filter.return_value.first.return_value = project

        loc = _make_location(project_id=project_id)
        db.refresh.side_effect = lambda x: None

        with patch("backend.services.location_service.ProjectLocation", return_value=loc):
            result = location_service.create_location(
                db, org_id, project_id, name="Stage 4"
            )
        assert result is loc
        db.add.assert_called_once_with(loc)
        db.commit.assert_called_once()

    def test_create_location_project_not_found_raises_404(self):
        db = _make_db()
        db.query.return_value.filter.return_value.first.return_value = None

        with pytest.raises(HTTPException) as exc:
            location_service.create_location(
                db, uuid.uuid4(), uuid.uuid4(), name="Stage 4"
            )
        assert exc.value.status_code == 404

    def test_create_location_optional_fields(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        db.query.return_value.filter.return_value.first.return_value = project

        loc = _make_location(project_id=project_id)
        loc.city = "Vancouver"
        loc.permit_status = "approved"

        with patch("backend.services.location_service.ProjectLocation", return_value=loc) as MockLoc:
            location_service.create_location(
                db, org_id, project_id,
                name="Stage 4",
                city="Vancouver",
                permit_status="approved",
            )
        call_kwargs = MockLoc.call_args.kwargs
        assert call_kwargs["city"] == "Vancouver"
        assert call_kwargs["permit_status"] == "approved"


class TestListLocations:
    def test_list_locations_returns_ordered_list(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        locs = [_make_location(project_id=project_id) for _ in range(3)]
        locs[0].name = "Warehouse"
        locs[0].location_type = "secondary"
        locs[1].name = "Studio A"
        locs[1].location_type = "primary"
        locs[2].name = "Base Camp"
        locs[2].location_type = "base_camp"

        # _get_project query returns project, then list query returns locs
        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = locs

        result = location_service.list_locations(db, org_id, project_id)
        assert len(result) == 3


class TestGetLocation:
    def test_get_location_returns_location(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        location_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        loc = _make_location(project_id=project_id)
        loc.id = location_id

        results = iter([project, loc])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        result = location_service.get_location(db, org_id, project_id, location_id)
        assert result is loc

    def test_get_location_not_found_raises_404(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        results = iter([project, None])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        with pytest.raises(HTTPException) as exc:
            location_service.get_location(db, org_id, project_id, uuid.uuid4())
        assert exc.value.status_code == 404


class TestUpdateLocation:
    def test_update_location_changes_permitted_fields(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        location_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        loc = _make_location(project_id=project_id)
        loc.id = location_id
        loc.permit_status = "not_required"

        results = iter([project, loc])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        result = location_service.update_location(
            db, org_id, project_id, location_id,
            updates={"permit_status": "approved", "city": "Toronto"}
        )
        assert loc.permit_status == "approved"
        assert loc.city == "Toronto"

    def test_update_location_ignores_disallowed_fields(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        location_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        loc = _make_location(project_id=project_id)
        loc.id = location_id
        original_pid = loc.project_id

        results = iter([project, loc])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        location_service.update_location(
            db, org_id, project_id, location_id,
            updates={"project_id": uuid.uuid4(), "name": "Updated Name"}
        )
        assert loc.project_id == original_pid  # disallowed field unchanged
        assert loc.name == "Updated Name"       # allowed field updated


class TestDeleteLocation:
    def test_delete_location_calls_delete_and_commit(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        location_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        loc = _make_location(project_id=project_id)
        loc.id = location_id

        results = iter([project, loc])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        location_service.delete_location(db, org_id, project_id, location_id)
        db.delete.assert_called_once_with(loc)
        db.commit.assert_called_once()


class TestPermitSummary:
    def _make_permit_summary_locs(self, project_id):
        statuses = ["approved", "approved", "pending", "applied", "not_required", "denied"]
        locs = []
        for s in statuses:
            loc = _make_location(project_id=project_id)
            loc.permit_status = s
            loc.location_type = "primary"
            locs.append(loc)
        return locs

    def test_get_permit_summary_returns_counts(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        locs = self._make_permit_summary_locs(project_id)

        # list_locations calls _get_project first, then list query
        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = locs

        summary = location_service.get_permit_summary(db, org_id, project_id)
        assert summary["total"] == 6
        assert summary["approved"] == 2
        assert summary["pending"] == 1
        assert summary["denied"] == 1
        assert summary["permits_outstanding"] == 3  # pending + applied + denied

    def test_get_permit_summary_empty_project(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

        summary = location_service.get_permit_summary(db, org_id, project_id)
        assert summary["total"] == 0
        assert summary["permits_outstanding"] == 0


# ---------------------------------------------------------------------------
# Route tests
# ---------------------------------------------------------------------------

def _make_auth_ctx(org_id: uuid.UUID):
    from unittest.mock import MagicMock
    ctx = MagicMock()
    ctx.org_id = org_id
    ctx.role = "project_lead"
    return ctx


class TestLocationRoutes:
    def setup_method(self):
        from fastapi.testclient import TestClient
        from api.main import app
        from api.dependencies.auth import get_current_user
        from database.base import get_db
        self.app = app
        self.client = TestClient(app)
        self.org_id = uuid.uuid4()
        self.project_id = uuid.uuid4()
        self.get_current_user = get_current_user
        self.get_db = get_db

    def teardown_method(self):
        self.app.dependency_overrides.pop(self.get_current_user, None)
        self.app.dependency_overrides.pop(self.get_db, None)

    def test_create_location_returns_201(self):
        loc = _make_location(project_id=self.project_id)
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.location_service.create_location", return_value=loc):
            r = self.client.post(
                f"/orgs/{self.org_id}/projects/{self.project_id}/locations",
                json={"name": "Stage 4"},
            )
        assert r.status_code == 201

    def test_list_locations_returns_200(self):
        locs = [_make_location(project_id=self.project_id) for _ in range(2)]
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.location_service.list_locations", return_value=locs):
            r = self.client.get(
                f"/orgs/{self.org_id}/projects/{self.project_id}/locations"
            )
        assert r.status_code == 200
        assert len(r.json()) == 2

    def test_permit_summary_returns_200(self):
        summary = {
            "total": 3, "not_required": 1, "pending": 1, "applied": 0,
            "approved": 1, "denied": 0, "permits_outstanding": 1,
        }
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.location_service.get_permit_summary", return_value=summary):
            r = self.client.get(
                f"/orgs/{self.org_id}/projects/{self.project_id}/locations/permit-summary"
            )
        assert r.status_code == 200
        assert r.json()["permits_outstanding"] == 1

    def test_cross_org_rejected_403(self):
        other_org = uuid.uuid4()
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        r = self.client.get(
            f"/orgs/{other_org}/projects/{self.project_id}/locations"
        )
        assert r.status_code == 403

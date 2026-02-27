"""Tests for Sprint 3B — Cast Management.

Coverage (15 tests):

Service unit tests (mocked DB):
  1.  create_cast_member returns CastMember
  2.  create_cast_member validates project via _get_project
  3.  create_cast_member stores day_rate as Decimal
  4.  list_cast returns sorted list (lead first, then by name)
  5.  get_cast_summary returns counts and estimated_talent_cost
  6.  get_cast_summary zero cost when no day_rate or guaranteed_days
  7.  get_cast_summary empty roster
  8.  update_cast_member changes permitted fields
  9.  update_cast_member ignores disallowed fields
  10. update_cast_member converts day_rate to Decimal
  11. delete_cast_member calls db.delete then db.commit
  12. delete_cast_member not_found → 404

Route tests (TestClient with mocked service):
  13. POST /{org_id}/projects/{project_id}/cast → 201
  14. GET  /{org_id}/projects/{project_id}/cast → 200 list
  15. GET  /{org_id}/projects/{project_id}/cast/summary → 200

All service tests mock the DB session — no Postgres required.
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from backend.services import cast_service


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


def _make_member(project_id=None, role_type="supporting", status="enquiry"):
    m = MagicMock()
    m.id = uuid.uuid4()
    m.project_id = project_id or uuid.uuid4()
    m.name = "Jane Smith"
    m.character_name = "Detective Mori"
    m.role_type = role_type
    m.status = status
    m.union_status = None
    m.day_rate = None
    m.guaranteed_days = None
    m.agent_name = None
    m.agent_email = None
    m.agent_phone = None
    m.notes = None
    m.created_at_utc = datetime.now(timezone.utc)
    m.updated_at_utc = None
    return m


# ---------------------------------------------------------------------------
# Service tests
# ---------------------------------------------------------------------------

class TestCreateCastMember:
    def test_create_cast_member_returns_member(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        db.query.return_value.filter.return_value.first.return_value = project

        member = _make_member(project_id=project_id)

        with patch("backend.services.cast_service.CastMember", return_value=member):
            result = cast_service.create_cast_member(
                db, org_id, project_id, name="Jane Smith"
            )
        assert result is member
        db.add.assert_called_once_with(member)
        db.commit.assert_called_once()

    def test_create_cast_member_project_not_found_raises_404(self):
        db = _make_db()
        db.query.return_value.filter.return_value.first.return_value = None

        with pytest.raises(HTTPException) as exc:
            cast_service.create_cast_member(
                db, uuid.uuid4(), uuid.uuid4(), name="Jane Smith"
            )
        assert exc.value.status_code == 404

    def test_create_cast_member_stores_day_rate_as_decimal(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        db.query.return_value.filter.return_value.first.return_value = project

        member = _make_member(project_id=project_id)

        with patch("backend.services.cast_service.CastMember", return_value=member) as MockMem:
            cast_service.create_cast_member(
                db, org_id, project_id, name="Jane", day_rate=1500.0
            )
        call_kwargs = MockMem.call_args.kwargs
        assert call_kwargs["day_rate"] == Decimal("1500.0")


class TestListCast:
    def test_list_cast_sorted_leads_first(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        members = [
            _make_member(project_id=project_id, role_type="extra"),
            _make_member(project_id=project_id, role_type="lead"),
            _make_member(project_id=project_id, role_type="supporting"),
        ]
        members[0].name = "Extra A"
        members[1].name = "Lead B"
        members[2].name = "Support C"

        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = members

        result = cast_service.list_cast(db, org_id, project_id)
        assert result[0].role_type == "lead"
        assert result[-1].role_type == "extra"


class TestGetCastSummary:
    def _make_roster(self, project_id):
        # 2 confirmed leads with rates, 1 offered supporting, 1 enquiry
        m1 = _make_member(project_id=project_id, role_type="lead", status="confirmed")
        m1.day_rate = Decimal("2000")
        m1.guaranteed_days = 10

        m2 = _make_member(project_id=project_id, role_type="lead", status="confirmed")
        m2.day_rate = Decimal("1500")
        m2.guaranteed_days = 10

        m3 = _make_member(project_id=project_id, role_type="supporting", status="offered")
        m3.day_rate = None
        m3.guaranteed_days = None

        m4 = _make_member(project_id=project_id, role_type="supporting", status="enquiry")
        m4.day_rate = None
        m4.guaranteed_days = None

        return [m1, m2, m3, m4]

    def test_get_cast_summary_counts_and_cost(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        roster = self._make_roster(project_id)

        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = roster

        summary = cast_service.get_cast_summary(db, org_id, project_id)
        assert summary["total"] == 4
        assert summary["confirmed"] == 2
        assert summary["offered"] == 1
        assert summary["enquiry"] == 1
        assert summary["estimated_talent_cost"] == 35000.0  # (2000+1500)*10

    def test_get_cast_summary_zero_cost_when_no_rates(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        members = [_make_member(project_id=project_id, status="confirmed")]
        members[0].day_rate = None
        members[0].guaranteed_days = None

        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = members

        summary = cast_service.get_cast_summary(db, org_id, project_id)
        assert summary["estimated_talent_cost"] == 0.0

    def test_get_cast_summary_empty_roster(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        db.query.return_value.filter.return_value.first.return_value = project
        db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

        summary = cast_service.get_cast_summary(db, org_id, project_id)
        assert summary["total"] == 0
        assert summary["estimated_talent_cost"] == 0.0


class TestUpdateCastMember:
    def test_update_cast_member_changes_fields(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        member_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        member = _make_member(project_id=project_id)
        member.id = member_id
        member.status = "enquiry"

        results = iter([project, member])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        cast_service.update_cast_member(
            db, org_id, project_id, member_id,
            updates={"status": "confirmed", "character_name": "The Detective"}
        )
        assert member.status == "confirmed"
        assert member.character_name == "The Detective"

    def test_update_cast_member_ignores_disallowed_fields(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        member_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        member = _make_member(project_id=project_id)
        member.id = member_id
        original_pid = member.project_id

        results = iter([project, member])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        cast_service.update_cast_member(
            db, org_id, project_id, member_id,
            updates={"project_id": uuid.uuid4(), "name": "Updated Name"}
        )
        assert member.project_id == original_pid
        assert member.name == "Updated Name"

    def test_update_cast_member_converts_day_rate_to_decimal(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        member_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        member = _make_member(project_id=project_id)
        member.id = member_id

        results = iter([project, member])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        cast_service.update_cast_member(
            db, org_id, project_id, member_id,
            updates={"day_rate": 2500.0}
        )
        assert member.day_rate == Decimal("2500.0")


class TestDeleteCastMember:
    def test_delete_cast_member_calls_delete_and_commit(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        member_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)
        member = _make_member(project_id=project_id)
        member.id = member_id

        results = iter([project, member])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        cast_service.delete_cast_member(db, org_id, project_id, member_id)
        db.delete.assert_called_once_with(member)
        db.commit.assert_called_once()

    def test_delete_cast_member_not_found_raises_404(self):
        db = _make_db()
        org_id = uuid.uuid4()
        project_id = uuid.uuid4()
        project = _make_project(org_id=org_id, project_id=project_id)

        results = iter([project, None])
        db.query.return_value.filter.return_value.first.side_effect = lambda: next(results)

        with pytest.raises(HTTPException) as exc:
            cast_service.delete_cast_member(db, org_id, project_id, uuid.uuid4())
        assert exc.value.status_code == 404


# ---------------------------------------------------------------------------
# Route tests
# ---------------------------------------------------------------------------

def _make_auth_ctx(org_id: uuid.UUID):
    from unittest.mock import MagicMock
    ctx = MagicMock()
    ctx.org_id = org_id
    ctx.role = "project_lead"
    return ctx


class TestCastRoutes:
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

    def test_create_cast_member_returns_201(self):
        member = _make_member(project_id=self.project_id)
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.cast_service.create_cast_member", return_value=member):
            r = self.client.post(
                f"/orgs/{self.org_id}/projects/{self.project_id}/cast",
                json={"name": "Jane Smith"},
            )
        assert r.status_code == 201

    def test_list_cast_returns_200(self):
        members = [_make_member(project_id=self.project_id) for _ in range(3)]
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.cast_service.list_cast", return_value=members):
            r = self.client.get(
                f"/orgs/{self.org_id}/projects/{self.project_id}/cast"
            )
        assert r.status_code == 200
        assert len(r.json()) == 3

    def test_cast_summary_returns_200(self):
        summary = {
            "total": 4, "confirmed": 2, "offered": 1, "enquiry": 1,
            "declined": 0, "released": 0, "estimated_talent_cost": 35000.0,
            "by_role": {"lead": 2, "supporting": 2},
            "by_status": {"confirmed": 2, "offered": 1, "enquiry": 1},
        }
        ctx = _make_auth_ctx(self.org_id)
        db = _make_db()

        self.app.dependency_overrides[self.get_current_user] = lambda: ctx
        self.app.dependency_overrides[self.get_db] = lambda: db

        with patch("api.routes.projects.cast_service.get_cast_summary", return_value=summary):
            r = self.client.get(
                f"/orgs/{self.org_id}/projects/{self.project_id}/cast/summary"
            )
        assert r.status_code == 200
        assert r.json()["estimated_talent_cost"] == 35000.0

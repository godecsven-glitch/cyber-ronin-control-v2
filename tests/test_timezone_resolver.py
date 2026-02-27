"""Tests for Phase 23E — Timezone Infrastructure.

Coverage (12 tests):

Resolver tests (core/timezone_resolver.py):
  1.  project.timezone wins over user and org
  2.  project.timezone=None → user.timezone wins
  3.  user.timezone=None → org.default_timezone wins
  4.  all None → "UTC"
  5.  project=None explicitly → user.timezone wins over org

format_timestamp tests (core/timezone.py):
  6.  utc field is unchanged from input
  7.  CET winter offset correct (UTC+1 → local hour +1)
  8.  CEST summer DST offset correct (UTC+2 → local hour +2)
  9.  timezone field carries the IANA string passed in

Schema formatting tests (via from_model, no DB):
  10. AuditLogResponse.from_model — created_at_formatted uses passed timezone
  11. OrgAlertResponse.from_model — trigger_timestamp_formatted uses passed timezone
  12. OrgReadinessSnapshotResponse.from_model — calculated_at_formatted uses passed timezone

All tests: No database. No Postgres. Pure unit tests.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from core.timezone import format_timestamp
from core.timezone_resolver import resolve_timezone


# ===========================================================================
# Helpers
# ===========================================================================

def _mock_obj(**attrs):
    """Return a MagicMock with given attributes set."""
    obj = MagicMock()
    for k, v in attrs.items():
        setattr(obj, k, v)
    return obj


# ===========================================================================
# 1–5: resolve_timezone — priority chain
# ===========================================================================

def test_resolver_project_wins():
    """project.timezone wins over user.timezone and org.default_timezone."""
    project = _mock_obj(timezone="Asia/Tokyo")
    user = _mock_obj(timezone="America/New_York")
    org = _mock_obj(default_timezone="Europe/Berlin")
    assert resolve_timezone(project=project, user=user, org=org) == "Asia/Tokyo"


def test_resolver_project_none_user_wins():
    """project.timezone=None → fall through to user.timezone."""
    project = _mock_obj(timezone=None)
    user = _mock_obj(timezone="America/Chicago")
    org = _mock_obj(default_timezone="Europe/Berlin")
    assert resolve_timezone(project=project, user=user, org=org) == "America/Chicago"


def test_resolver_user_none_org_wins():
    """user.timezone=None → fall through to org.default_timezone."""
    user = _mock_obj(timezone=None)
    org = _mock_obj(default_timezone="Europe/Paris")
    assert resolve_timezone(project=None, user=user, org=org) == "Europe/Paris"


def test_resolver_all_none_returns_utc():
    """All None → safe fallback is UTC."""
    assert resolve_timezone(project=None, user=None, org=None) == "UTC"


def test_resolver_project_explicit_none_user_wins():
    """project=None (no project context) → user.timezone is used."""
    user = _mock_obj(timezone="Pacific/Auckland")
    org = _mock_obj(default_timezone="UTC")
    assert resolve_timezone(project=None, user=user, org=org) == "Pacific/Auckland"


# ===========================================================================
# 6–9: format_timestamp — correctness
# ===========================================================================

def test_format_timestamp_utc_field_unchanged():
    """utc field in output is the ISO representation of the input datetime."""
    utc_dt = datetime(2026, 2, 19, 10, 0, 0, tzinfo=timezone.utc)
    result = format_timestamp(utc_dt, "UTC")
    assert result["utc"] == utc_dt.isoformat()


def test_format_timestamp_cet_winter_offset():
    """10:00 UTC → 11:00 CET (UTC+1 in January)."""
    utc_dt = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
    result = format_timestamp(utc_dt, "Europe/Berlin")
    # local ISO should show +01:00 offset, hour=11
    assert "+01:00" in result["local"]
    assert result["local"].startswith("2026-01-15T11:")


def test_format_timestamp_cest_summer_dst():
    """10:00 UTC → 12:00 CEST (UTC+2 in July, DST)."""
    utc_dt = datetime(2026, 7, 15, 10, 0, 0, tzinfo=timezone.utc)
    result = format_timestamp(utc_dt, "Europe/Berlin")
    # local ISO should show +02:00 offset, hour=12
    assert "+02:00" in result["local"]
    assert result["local"].startswith("2026-07-15T12:")


def test_format_timestamp_timezone_field_is_iana_string():
    """timezone field in result is the exact IANA string passed in."""
    utc_dt = datetime(2026, 2, 19, 8, 0, 0, tzinfo=timezone.utc)
    result = format_timestamp(utc_dt, "America/Los_Angeles")
    assert result["timezone"] == "America/Los_Angeles"


# ===========================================================================
# 10–12: Schema from_model — formatted fields are wired correctly
# ===========================================================================

def test_audit_schema_formatted_field():
    """AuditLogResponse.from_model passes timezone to created_at_formatted."""
    from api.models.audit_schemas import AuditLogResponse

    row = MagicMock()
    row.id = uuid.uuid4()
    row.org_id = uuid.uuid4()
    row.actor_id = uuid.uuid4()
    row.action_type = "ROLE_CHANGED"
    row.entity_type = "USER"
    row.entity_id = uuid.uuid4()
    row.metadata_json = {}
    row.created_at = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)

    response = AuditLogResponse.from_model(row, "Europe/Berlin")

    assert response.created_at_formatted.timezone == "Europe/Berlin"
    # 10:00 UTC → 11:00 CET in winter
    assert "+01:00" in response.created_at_formatted.local
    # utc field unchanged
    assert response.created_at_formatted.utc == row.created_at.isoformat()


def test_alert_schema_formatted_field():
    """OrgAlertResponse.from_model passes timezone to trigger_timestamp_formatted."""
    from api.models.org_alert_schemas import OrgAlertResponse

    row = MagicMock()
    row.id = uuid.uuid4()
    row.org_id = uuid.uuid4()
    row.previous_score = 75.0
    row.current_score = 45.0
    row.severity = "CRITICAL"
    row.reason = "ORG_ENTERED_RED"
    row.metadata_json = {}
    row.trigger_timestamp_utc = datetime(2026, 7, 15, 10, 0, 0, tzinfo=timezone.utc)
    row.ack_timestamp_utc = None
    row.acknowledged_by = None
    row.mitigation_note = None

    response = OrgAlertResponse.from_model(row, "Europe/Berlin")

    assert response.trigger_timestamp_formatted.timezone == "Europe/Berlin"
    # 10:00 UTC → 12:00 CEST in summer
    assert "+02:00" in response.trigger_timestamp_formatted.local
    # No ack → ack_timestamp_formatted is None
    assert response.ack_timestamp_formatted is None


def test_readiness_schema_formatted_field():
    """OrgReadinessSnapshotResponse.from_model passes timezone to calculated_at_formatted."""
    from api.models.org_readiness_schemas import OrgReadinessSnapshotResponse

    row = MagicMock()
    row.id = uuid.uuid4()
    row.org_id = uuid.uuid4()
    row.readiness_score = 82.0
    row.state = "GREEN"
    row.project_count = 3
    row.breakdown_json = {"crew": 100}
    row.timestamp_utc = datetime(2026, 2, 19, 9, 0, 0, tzinfo=timezone.utc)
    row.calculation_version = "1.0"

    response = OrgReadinessSnapshotResponse.from_model(row, "Asia/Tokyo")

    assert response.calculated_at_formatted.timezone == "Asia/Tokyo"
    # Tokyo is UTC+9 — 09:00 UTC → 18:00 JST
    assert "+09:00" in response.calculated_at_formatted.local
    # utc field unchanged
    assert response.calculated_at_formatted.utc == row.timestamp_utc.isoformat()

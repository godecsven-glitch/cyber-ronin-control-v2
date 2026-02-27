"""Tests for tier-based feature gate and monthly cap enforcement (Phase 22)."""

import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from api.middleware.tier_enforcement import (
    _count_monthly_publishes,
    _identify_feature,
    _is_publish_endpoint,
    _requires_pro,
    require_tier,
)
from core.constants import TIER_ENTERPRISE, TIER_FREE, TIER_PRO
from core.exceptions import TierFeatureError, TierLimitError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_request(
    path: str = "/call-sheets/some-id/publish",
    method: str = "POST",
    org_id: uuid.UUID | None = None,
    org_tier: str = TIER_PRO,
) -> MagicMock:
    req = MagicMock(spec=Request)
    req.url = MagicMock()
    req.url.path = path
    req.method = method
    req.state = MagicMock()
    req.state.org_id = org_id
    req.state.org_tier = org_tier
    return req


# ---------------------------------------------------------------------------
# _requires_pro helper
# ---------------------------------------------------------------------------

class TestRequiresPro:
    def test_integrity_path_requires_pro(self):
        assert _requires_pro("/call-sheets/some-id/integrity") is True

    def test_user_documents_requires_pro(self):
        assert _requires_pro("/user-documents/") is True

    def test_documents_requires_pro(self):
        assert _requires_pro("/documents/some-id/render") is True

    def test_call_sheets_does_not_require_pro(self):
        assert _requires_pro("/call-sheets/") is False

    def test_publish_does_not_require_pro(self):
        assert _requires_pro("/call-sheets/some-id/publish") is False


# ---------------------------------------------------------------------------
# _is_publish_endpoint helper
# ---------------------------------------------------------------------------

class TestIsPublishEndpoint:
    def test_post_publish_is_publish(self):
        req = _make_request("/call-sheets/id/publish", method="POST")
        assert _is_publish_endpoint(req) is True

    def test_get_publish_is_not_publish(self):
        req = _make_request("/call-sheets/id/publish", method="GET")
        assert _is_publish_endpoint(req) is False

    def test_unrelated_post_is_not_publish(self):
        req = _make_request("/call-sheets/", method="POST")
        assert _is_publish_endpoint(req) is False


# ---------------------------------------------------------------------------
# require_tier — dev mode bypass
# ---------------------------------------------------------------------------

class TestRequireTierDevBypass:
    def test_org_id_none_skips_all_checks(self):
        """When org_id is None (dev/static-key mode), no checks run."""
        req = _make_request(
            path="/user-documents/",
            org_id=None,
            org_tier=TIER_FREE,
        )
        db = MagicMock()
        # Should not raise
        require_tier(req, _auth=None, db=db)


# ---------------------------------------------------------------------------
# require_tier — feature gate
# ---------------------------------------------------------------------------

class TestRequireTierFeatureGate:
    def test_free_tier_blocked_on_integrity_monitor(self):
        """FREE org → 403 on /integrity endpoint."""
        req = _make_request(
            path="/call-sheets/id/integrity",
            method="GET",
            org_id=uuid.uuid4(),
            org_tier=TIER_FREE,
        )
        db = MagicMock()
        with pytest.raises(TierFeatureError) as exc_info:
            require_tier(req, _auth=None, db=db)
        assert exc_info.value.status_code == 403

    def test_free_tier_blocked_on_documents(self):
        """FREE org → 403 on /documents endpoint."""
        req = _make_request(
            path="/documents/id/render",
            method="POST",
            org_id=uuid.uuid4(),
            org_tier=TIER_FREE,
        )
        db = MagicMock()
        with pytest.raises(TierFeatureError) as exc_info:
            require_tier(req, _auth=None, db=db)
        assert exc_info.value.status_code == 403

    def test_pro_tier_allowed_on_integrity_monitor(self):
        """PRO org → feature gate passes on /integrity."""
        req = _make_request(
            path="/call-sheets/id/integrity",
            method="GET",
            org_id=uuid.uuid4(),
            org_tier=TIER_PRO,
        )
        db = MagicMock()
        # count query not relevant here (not a publish endpoint)
        require_tier(req, _auth=None, db=db)  # no exception

    def test_enterprise_tier_allowed_everywhere(self):
        """ENTERPRISE org → all feature gates pass."""
        for path in ["/integrity", "/user-documents/", "/documents/id/render", "/org-readiness/id"]:
            req = _make_request(
                path=path,
                method="GET",
                org_id=uuid.uuid4(),
                org_tier=TIER_ENTERPRISE,
            )
            db = MagicMock()
            require_tier(req, _auth=None, db=db)  # no exception


# ---------------------------------------------------------------------------
# require_tier — monthly publish cap
# ---------------------------------------------------------------------------

class TestRequireTierMonthlyCap:
    def _mock_db_count(self, db: MagicMock, count: int) -> None:
        db.query.return_value.filter.return_value.scalar.return_value = count

    def test_free_tier_cap_exceeded_raises_402(self):
        """FREE org at cap (50) → 402."""
        req = _make_request(
            path="/call-sheets/id/publish",
            method="POST",
            org_id=uuid.uuid4(),
            org_tier=TIER_FREE,
        )
        db = MagicMock()
        self._mock_db_count(db, 50)

        with pytest.raises(TierLimitError) as exc_info:
            require_tier(req, _auth=None, db=db)
        assert exc_info.value.status_code == 402

    def test_pro_tier_below_cap_allowed(self):
        """PRO org with 499 publishes → still allowed."""
        req = _make_request(
            path="/call-sheets/id/publish",
            method="POST",
            org_id=uuid.uuid4(),
            org_tier=TIER_PRO,
        )
        db = MagicMock()
        self._mock_db_count(db, 499)
        require_tier(req, _auth=None, db=db)  # no exception

    def test_pro_tier_at_cap_raises_402(self):
        """PRO org at cap (500) → 402."""
        req = _make_request(
            path="/call-sheets/id/publish",
            method="POST",
            org_id=uuid.uuid4(),
            org_tier=TIER_PRO,
        )
        db = MagicMock()
        self._mock_db_count(db, 500)

        with pytest.raises(TierLimitError) as exc_info:
            require_tier(req, _auth=None, db=db)
        assert exc_info.value.status_code == 402

    def test_non_publish_endpoint_skips_cap_check(self):
        """GET request to /call-sheets → no cap check."""
        req = _make_request(
            path="/call-sheets/id",
            method="GET",
            org_id=uuid.uuid4(),
            org_tier=TIER_FREE,
        )
        db = MagicMock()
        require_tier(req, _auth=None, db=db)  # no exception, db not queried for cap

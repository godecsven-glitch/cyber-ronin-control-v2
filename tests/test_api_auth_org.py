"""Tests for org-based API key authentication (Phase 22 DB key lookup path).

Covers the new DB resolution path while verifying backward compat
with the static env var path used by all pre-Phase-22 tests.
"""

import hashlib
import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi import BackgroundTasks
from fastapi.testclient import TestClient
from starlette.requests import Request

from api.middleware.auth import API_KEY_HEADER, _secure_compare, require_api_key
from core.constants import TIER_ENTERPRISE, TIER_FREE, TIER_PRO


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_request(headers: dict | None = None) -> MagicMock:
    req = MagicMock(spec=Request)
    req.headers = headers or {}
    req.client = MagicMock()
    req.client.host = "127.0.0.1"
    req.state = MagicMock()
    return req


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Test: static env var path (backward compat — must remain unchanged)
# ---------------------------------------------------------------------------

class TestStaticKeyBackwardCompat:
    def test_static_env_key_sets_no_org_id(self, monkeypatch):
        """When key matches env var, org_id=None and tier=enterprise."""
        monkeypatch.setenv("CYBER_RONIN_API_KEY", "test-api-key")
        from core.config import initialize_config, reset_config
        reset_config()
        initialize_config()

        req = _make_request(headers={API_KEY_HEADER: "test-api-key"})
        bg = BackgroundTasks()
        db = MagicMock()

        require_api_key(req, bg, db)

        assert req.state.org_id is None
        assert req.state.org_tier == TIER_ENTERPRISE

    def test_dev_mode_no_key_configured_bypasses(self, monkeypatch):
        """Dev mode: no env var set → auth bypassed, tier=enterprise."""
        monkeypatch.delenv("CYBER_RONIN_API_KEY", raising=False)
        from core.config import initialize_config, reset_config
        reset_config()
        initialize_config()

        req = _make_request()
        bg = BackgroundTasks()
        db = MagicMock()

        require_api_key(req, bg, db)

        assert req.state.org_id is None
        assert req.state.org_tier == TIER_ENTERPRISE


# ---------------------------------------------------------------------------
# Test: DB key lookup path
# ---------------------------------------------------------------------------

class TestDBKeyLookup:
    def _make_org(self, tier: str = TIER_PRO, status: str = "active") -> MagicMock:
        org = MagicMock()
        org.id = uuid.uuid4()
        org.tier = tier
        org.status = status
        return org

    def _make_api_key_row(self, org_id: uuid.UUID) -> MagicMock:
        row = MagicMock()
        row.id = uuid.uuid4()
        row.org_id = org_id
        row.is_active = True
        return row

    def test_valid_db_key_sets_org_id_and_tier(self, monkeypatch):
        """DB key resolves to org → request.state populated correctly."""
        org = self._make_org(tier=TIER_PRO)
        api_key_row = self._make_api_key_row(org.id)

        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = api_key_row
        db.get.return_value = org

        req = _make_request(headers={API_KEY_HEADER: "cr_live_validkey"})
        bg = BackgroundTasks()

        require_api_key(req, bg, db)

        assert req.state.org_id == org.id
        assert req.state.org_tier == TIER_PRO

    def test_unknown_key_raises_403(self, monkeypatch):
        """Key not found in DB → 403."""
        from fastapi import HTTPException

        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = None

        req = _make_request(headers={API_KEY_HEADER: "cr_live_unknown"})
        bg = BackgroundTasks()

        with pytest.raises(HTTPException) as exc_info:
            require_api_key(req, bg, db)
        assert exc_info.value.status_code == 403

    def test_inactive_key_raises_403(self, monkeypatch):
        """Inactive key (is_active=False) is not returned by query → 403."""
        # The query filters by is_active=True, so inactive rows return None
        from fastapi import HTTPException

        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = None

        req = _make_request(headers={API_KEY_HEADER: "cr_live_inactive"})
        bg = BackgroundTasks()

        with pytest.raises(HTTPException) as exc_info:
            require_api_key(req, bg, db)
        assert exc_info.value.status_code == 403

    def test_suspended_org_raises_403(self, monkeypatch):
        """Org with status=suspended → 403."""
        from fastapi import HTTPException

        org = self._make_org(status="suspended")
        api_key_row = self._make_api_key_row(org.id)

        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = api_key_row
        db.get.return_value = org

        req = _make_request(headers={API_KEY_HEADER: "cr_live_suspended"})
        bg = BackgroundTasks()

        with pytest.raises(HTTPException) as exc_info:
            require_api_key(req, bg, db)
        assert exc_info.value.status_code == 403

    def test_missing_key_header_raises_401(self):
        """No X-API-Key header → 401."""
        from fastapi import HTTPException

        db = MagicMock()
        req = _make_request(headers={})
        bg = BackgroundTasks()

        with pytest.raises(HTTPException) as exc_info:
            require_api_key(req, bg, db)
        assert exc_info.value.status_code == 401

    def test_free_tier_org_key_sets_free_tier(self):
        """DB key for FREE org → org_tier=free on request.state."""
        org = self._make_org(tier=TIER_FREE)
        api_key_row = self._make_api_key_row(org.id)

        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = api_key_row
        db.get.return_value = org

        req = _make_request(headers={API_KEY_HEADER: "cr_live_freekey"})
        bg = BackgroundTasks()

        require_api_key(req, bg, db)

        assert req.state.org_tier == TIER_FREE


# ---------------------------------------------------------------------------
# Test: _secure_compare utility
# ---------------------------------------------------------------------------

class TestSecureCompare:
    def test_equal_strings(self):
        assert _secure_compare("abc", "abc") is True

    def test_unequal_strings(self):
        assert _secure_compare("abc", "xyz") is False

    def test_different_lengths(self):
        assert _secure_compare("abc", "abcd") is False

    def test_none_b(self):
        assert _secure_compare("abc", None) is False

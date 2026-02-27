"""Tests for Phase 23A: Role permission model and auth dependency.

Tests:
  test_role_permissions       — permission matrix (owner/org_admin/member)
  test_get_current_user_valid — valid Bearer token → UserContext
  test_get_current_user_no_token  — missing Bearer → 401
  test_get_current_user_bad_token — invalid JWT → 401
  test_require_auth_jwt       — JWT path sets request.state correctly
  test_require_auth_api_key   — API key fallback works (backward compat)
  test_require_role_pass      — caller has required role → allowed
  test_require_role_fail      — caller lacks required role → 403
  test_dual_auth_prefers_jwt  — Bearer takes priority over X-API-Key
"""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from core.auth import UserContext, create_access_token


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ctx(role: str = "owner", tier: str = "free") -> UserContext:
    return UserContext(
        user_id=uuid.uuid4(),
        email="user@test.com",
        org_id=uuid.uuid4(),
        role=role,
        tier=tier,
    )


def _bearer(role: str = "owner", tier: str = "free") -> str:
    user_id = uuid.uuid4()
    org_id = uuid.uuid4()
    return create_access_token(
        user_id=user_id,
        email="user@test.com",
        org_id=org_id,
        role=role,
        tier=tier,
    )


# ---------------------------------------------------------------------------
# test_role_permissions — permission matrix
# ---------------------------------------------------------------------------

def test_owner_can_publish():
    from api.dependencies.auth import can_publish
    assert can_publish("owner") is True


def test_org_admin_can_publish():
    from api.dependencies.auth import can_publish
    assert can_publish("org_admin") is True


def test_member_cannot_publish():
    from api.dependencies.auth import can_publish
    assert can_publish("member") is False


def test_project_lead_cannot_publish():
    from api.dependencies.auth import can_publish
    assert can_publish("project_lead") is False


def test_owner_can_manage_members():
    from api.dependencies.auth import can_manage_members
    assert can_manage_members("owner") is True


def test_org_admin_cannot_manage_members():
    from api.dependencies.auth import can_manage_members
    assert can_manage_members("org_admin") is False


def test_member_cannot_manage_members():
    from api.dependencies.auth import can_manage_members
    assert can_manage_members("member") is False


def test_owner_can_view_org_index():
    from api.dependencies.auth import can_view_org_index
    assert can_view_org_index("owner") is True


def test_org_admin_can_view_org_index():
    from api.dependencies.auth import can_view_org_index
    assert can_view_org_index("org_admin") is True


def test_executive_can_view_org_index():
    from api.dependencies.auth import can_view_org_index
    assert can_view_org_index("executive") is True


def test_member_cannot_view_org_index():
    from api.dependencies.auth import can_view_org_index
    assert can_view_org_index("member") is False


def test_project_lead_cannot_view_org_index():
    from api.dependencies.auth import can_view_org_index
    assert can_view_org_index("project_lead") is False


# ---------------------------------------------------------------------------
# test_role_ordering
# ---------------------------------------------------------------------------

def test_role_rank_ordering():
    """Roles rank correctly: member < project_lead < org_admin < executive < owner."""
    from api.dependencies.auth import _role_rank
    assert _role_rank("member") < _role_rank("project_lead")
    assert _role_rank("project_lead") < _role_rank("org_admin")
    assert _role_rank("org_admin") < _role_rank("executive")
    assert _role_rank("executive") < _role_rank("owner")


def test_unknown_role_ranks_zero():
    from api.dependencies.auth import _role_rank
    assert _role_rank("unknown_role") == 0


# ---------------------------------------------------------------------------
# test_get_current_user
# ---------------------------------------------------------------------------

def test_get_current_user_valid_token():
    """Valid Bearer JWT extracts UserContext correctly."""
    from api.dependencies.auth import get_current_user

    token = _bearer(role="owner", tier="pro")
    request = MagicMock()
    request.headers = {"Authorization": f"Bearer {token}"}

    ctx = get_current_user(request)
    assert ctx.role == "owner"
    assert ctx.tier == "pro"
    assert ctx.email == "user@test.com"


def test_get_current_user_no_token():
    """Missing Authorization header raises 401."""
    from api.dependencies.auth import get_current_user
    from fastapi import HTTPException

    request = MagicMock()
    request.headers = {}

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(request)

    assert exc_info.value.status_code == 401


def test_get_current_user_wrong_scheme():
    """Non-Bearer authorization raises 401."""
    from api.dependencies.auth import get_current_user
    from fastapi import HTTPException

    request = MagicMock()
    request.headers = {"Authorization": "Basic dXNlcjpwYXNz"}

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(request)

    assert exc_info.value.status_code == 401


def test_get_current_user_invalid_token():
    """Malformed JWT raises 401."""
    from api.dependencies.auth import get_current_user
    from fastapi import HTTPException

    request = MagicMock()
    request.headers = {"Authorization": "Bearer not.a.real.jwt"}

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(request)

    assert exc_info.value.status_code == 401


def test_get_current_user_wrong_type():
    """Token with wrong type claim raises 401."""
    from api.dependencies.auth import get_current_user
    from fastapi import HTTPException
    from core.config import get_config
    from jose import jwt

    config = get_config()
    payload = {
        "sub": str(uuid.uuid4()),
        "email": "x@x.com",
        "org_id": None,
        "role": "owner",
        "tier": "free",
        "type": "refresh",  # WRONG type
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
    }
    wrong_type_token = jwt.encode(payload, config.jwt_secret or "dev", algorithm="HS256")

    request = MagicMock()
    request.headers = {"Authorization": f"Bearer {wrong_type_token}"}

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(request)

    assert exc_info.value.status_code == 401


# ---------------------------------------------------------------------------
# test_require_auth — dual-auth
# ---------------------------------------------------------------------------

def test_require_auth_jwt_path():
    """JWT Bearer token path sets request.state correctly."""
    from api.dependencies.auth import require_auth

    token = _bearer(role="owner", tier="enterprise")
    request = MagicMock()
    request.headers = {"Authorization": f"Bearer {token}"}
    request.state = MagicMock()

    background_tasks = MagicMock()
    db = MagicMock()

    ctx = require_auth(request, background_tasks, db)

    assert ctx is not None
    assert ctx.role == "owner"
    # state should be set for tier enforcement middleware
    assert request.state.org_tier == "enterprise"


def test_require_auth_api_key_fallback():
    """No Bearer token → falls back to X-API-Key auth."""
    from api.dependencies.auth import require_auth

    request = MagicMock()
    request.headers = {"X-API-Key": "test-api-key"}  # no Bearer
    request.state = MagicMock()

    background_tasks = MagicMock()
    db = MagicMock()

    # require_api_key is lazy-imported inside the function; patch source module
    with patch("api.middleware.auth.require_api_key") as mock_api_key:
        result = require_auth(request, background_tasks, db)

    mock_api_key.assert_called_once()
    assert result is None  # API key path returns None


def test_require_auth_no_credentials():
    """No Bearer and no API key → raises 401."""
    from api.dependencies.auth import require_auth
    from fastapi import HTTPException

    request = MagicMock()
    request.headers = {}  # no auth at all
    request.state = MagicMock()
    background_tasks = MagicMock()
    db = MagicMock()

    with patch("api.middleware.auth.require_api_key") as mock_api_key:
        # API key middleware raises 401 when no key
        mock_api_key.side_effect = HTTPException(status_code=401, detail="Missing key")

        with pytest.raises(HTTPException) as exc_info:
            require_auth(request, background_tasks, db)

    assert exc_info.value.status_code == 401


def test_dual_auth_prefers_jwt_over_api_key():
    """When both Bearer and X-API-Key are present, JWT is used (API key ignored)."""
    from api.dependencies.auth import require_auth

    token = _bearer(role="member", tier="free")
    request = MagicMock()
    request.headers = {
        "Authorization": f"Bearer {token}",
        "X-API-Key": "test-api-key",  # also present, should be ignored
    }
    request.state = MagicMock()
    background_tasks = MagicMock()
    db = MagicMock()

    with patch("api.middleware.auth.require_api_key") as mock_api_key:
        ctx = require_auth(request, background_tasks, db)

    mock_api_key.assert_not_called()  # API key path not taken
    assert ctx is not None
    assert ctx.role == "member"


# ---------------------------------------------------------------------------
# test_require_role
# ---------------------------------------------------------------------------

def test_require_role_pass():
    """Caller with sufficient role is allowed through."""
    from api.dependencies.auth import require_role

    owner_ctx = _ctx(role="owner")
    check = require_role("org_admin")

    # Calling the inner function directly
    result = check(owner_ctx)
    assert result == owner_ctx


def test_require_role_exact_match_pass():
    """Caller with exactly the minimum role passes."""
    from api.dependencies.auth import require_role

    ctx = _ctx(role="org_admin")
    check = require_role("org_admin")
    result = check(ctx)
    assert result == ctx


def test_require_role_insufficient_role():
    """Caller below minimum role gets 403."""
    from api.dependencies.auth import require_role
    from fastapi import HTTPException

    member_ctx = _ctx(role="member")
    check = require_role("org_admin")  # member < org_admin

    with pytest.raises(HTTPException) as exc_info:
        check(member_ctx)

    assert exc_info.value.status_code == 403

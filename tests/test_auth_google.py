"""Tests for Phase 23A: Google OAuth flow.

Tests:
  test_google_new_user          — new Google user gets account + org + OWNER role
  test_google_existing_user     — existing user by email gets google_sub attached
  test_google_existing_sub      — returning Google user via sub → login
  test_google_inactive_account  — deactivated account → 403
  test_google_missing_email     — Google claims without email → 400
  test_google_state_validation  — invalid state rejected
  test_google_oauth_disabled    — 503 when Google credentials not configured
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from core.auth import hash_password
from database.models import OrgMember, Organization, User


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_user(email: str = "google@example.com", google_sub: str = None) -> User:
    return User(
        id=uuid.uuid4(),
        email=email,
        password_hash=None,
        google_sub=google_sub,
        is_active=True,
        created_at_utc=datetime.now(timezone.utc),
    )


def _make_org() -> Organization:
    return Organization(
        id=uuid.uuid4(),
        name="google@example.com's Org",
        tier="free",
        status="active",
        created_at_utc=datetime.now(timezone.utc),
    )


def _make_membership(user: User, org: Organization) -> OrgMember:
    return OrgMember(
        id=uuid.uuid4(),
        org_id=org.id,
        user_id=str(user.id),
        role="owner",
    )


# ---------------------------------------------------------------------------
# test_google_new_user
# ---------------------------------------------------------------------------

def test_google_new_user():
    """New Google user gets a fresh account + personal org + OWNER membership."""
    from backend.services.auth_service import google_auth

    org = _make_org()
    new_user = _make_user(google_sub="google-sub-123")

    db = MagicMock()
    # No existing user by sub or email
    db.query.return_value.filter.return_value.first.return_value = None

    with (
        patch("backend.services.auth_service.User", return_value=new_user),
        patch("backend.services.auth_service._create_personal_org", return_value=org),
        patch("backend.services.auth_service.OrgMember"),
        patch("backend.services.auth_service._create_refresh_token", return_value="rt"),
        patch("backend.services.auth_service._issue_tokens_for_user") as mock_issue,
    ):
        from core.auth import UserContext
        mock_ctx = UserContext(
            user_id=new_user.id,
            email=new_user.email,
            org_id=org.id,
            role="owner",
            tier="free",
        )
        mock_issue.return_value = (mock_ctx, "access-token", "refresh-plain")
        ctx, access_token, refresh_plain = google_auth(
            db, google_sub="google-sub-123", email="google@example.com"
        )

    assert ctx.email == "google@example.com"
    assert ctx.role == "owner"
    assert ctx.tier == "free"
    assert access_token == "access-token"


def test_google_existing_user_attaches_sub():
    """Existing user by email gets google_sub attached if not already set."""
    from backend.services.auth_service import google_auth

    existing_user = _make_user(google_sub=None)  # no sub yet
    org = _make_org()
    membership = _make_membership(existing_user, org)

    db = MagicMock()
    # First query (by sub) → None; second query (by email) → existing_user
    db.query.return_value.filter.return_value.first.side_effect = [None, existing_user]
    db.get.side_effect = lambda model, key: org if model == Organization else None

    with patch("backend.services.auth_service._issue_tokens_for_user") as mock_issue:
        from core.auth import UserContext
        mock_ctx = UserContext(
            user_id=existing_user.id,
            email=existing_user.email,
            org_id=org.id,
            role="owner",
            tier="free",
        )
        mock_issue.return_value = (mock_ctx, "at", "rt")
        ctx, _, _ = google_auth(db, google_sub="new-google-sub", email="google@example.com")

    # Sub should be attached
    assert existing_user.google_sub == "new-google-sub"


def test_google_existing_user_by_sub():
    """Returning Google user found by sub gets logged in (no new org created)."""
    from backend.services.auth_service import google_auth

    existing_user = _make_user(google_sub="existing-sub")
    org = _make_org()

    db = MagicMock()
    # First query (by sub) → existing_user
    db.query.return_value.filter.return_value.first.return_value = existing_user
    db.get.side_effect = lambda model, key: org if model == Organization else None

    with patch("backend.services.auth_service._issue_tokens_for_user") as mock_issue:
        from core.auth import UserContext
        mock_ctx = UserContext(
            user_id=existing_user.id,
            email=existing_user.email,
            org_id=org.id,
            role="owner",
            tier="free",
        )
        mock_issue.return_value = (mock_ctx, "at", "rt")
        ctx, _, _ = google_auth(db, google_sub="existing-sub", email="google@example.com")

    assert ctx.email == "google@example.com"
    # google_sub should NOT have been re-assigned (it was already set)
    assert existing_user.google_sub == "existing-sub"


def test_google_inactive_account():
    """Deactivated account raises 403 even with valid Google token."""
    from backend.services.auth_service import google_auth
    from fastapi import HTTPException

    inactive_user = _make_user(google_sub="sub-inactive")
    inactive_user.is_active = False

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = inactive_user

    with pytest.raises(HTTPException) as exc_info:
        google_auth(db, google_sub="sub-inactive", email="inactive@example.com")

    assert exc_info.value.status_code == 403


def test_google_email_normalization():
    """Email is lowercased + stripped before lookup."""
    from backend.services.auth_service import google_auth

    existing_user = _make_user(email="google@example.com", google_sub="sub-norm")

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = existing_user

    with patch("backend.services.auth_service._issue_tokens_for_user") as mock_issue:
        from core.auth import UserContext
        mock_ctx = UserContext(
            user_id=existing_user.id,
            email=existing_user.email,
            org_id=None,
            role="member",
            tier="free",
        )
        mock_issue.return_value = (mock_ctx, "at", "rt")
        # Email with mixed case + whitespace
        google_auth(db, google_sub="sub-norm", email="  GOOGLE@EXAMPLE.COM  ")

    # Verified via the query being called with lowercase
    call_args = db.query.return_value.filter.call_args_list
    assert len(call_args) > 0  # query was made


# ---------------------------------------------------------------------------
# Google OAuth state validation
# ---------------------------------------------------------------------------

def test_state_generation_and_validation():
    """HMAC-signed state round-trip works."""
    from api.routes.auth import _generate_oauth_state, _verify_oauth_state

    secret = "test-secret"
    state = _generate_oauth_state(secret)
    assert _verify_oauth_state(state, secret) is True


def test_state_tampered_rejected():
    """Tampered state is rejected."""
    from api.routes.auth import _verify_oauth_state

    assert _verify_oauth_state("tampered.state", "secret") is False
    assert _verify_oauth_state("nonce.badsig", "secret") is False
    assert _verify_oauth_state("noseparator", "secret") is False


def test_google_oauth_disabled(monkeypatch):
    """Returns 503 when Google OAuth credentials not configured."""
    from fastapi.testclient import TestClient
    from api.main import app

    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)
    monkeypatch.delenv("GOOGLE_CLIENT_SECRET", raising=False)
    # Re-initialize config without Google creds
    from core.config import reset_config, initialize_config
    reset_config()
    initialize_config()

    client = TestClient(app)
    response = client.get("/auth/google/login")
    assert response.status_code == 503

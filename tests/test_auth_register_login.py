"""Tests for Phase 23A: Email registration and login flows.

Tests:
  test_register_user           — happy path, returns JWT + org OWNER
  test_register_duplicate      — 409 on duplicate email
  test_register_weak_password  — 422 on password < 8 chars
  test_login_success           — valid credentials → JWT
  test_login_invalid_password  — wrong password → 401
  test_login_unknown_email     — unknown email → 401 (no enumeration)
  test_refresh_rotation        — refresh token issued, valid, rotates
  test_refresh_revoked         — reuse of revoked token → 401
  test_token_expiry            — expired access token → 401 on protected route
  test_logout_clears_token     — logout revokes refresh token
  test_me_endpoint             — /auth/me returns profile with valid JWT
"""

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from core.auth import create_access_token, hash_password, generate_refresh_token
from database.models import OrgMember, Organization, RefreshToken, User


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_user(email: str = "test@example.com") -> User:
    user = User(
        id=uuid.uuid4(),
        email=email,
        password_hash=hash_password("Password123"),
        is_active=True,
        created_at_utc=datetime.now(timezone.utc),
    )
    return user


def _make_org(name: str = "Test Org", tier: str = "free") -> Organization:
    return Organization(
        id=uuid.uuid4(),
        name=name,
        tier=tier,
        status="active",
        created_at_utc=datetime.now(timezone.utc),
    )


def _make_membership(user: User, org: Organization, role: str = "owner") -> OrgMember:
    return OrgMember(
        id=uuid.uuid4(),
        org_id=org.id,
        user_id=str(user.id),
        role=role,
    )


def _make_token_response(access_token: str, user: User, org: Organization, role: str = "owner"):
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 900,
        "user_id": str(user.id),
        "email": user.email,
        "org_id": str(org.id),
        "role": role,
        "tier": org.tier,
    }


# ---------------------------------------------------------------------------
# test_register_user
# ---------------------------------------------------------------------------

def test_register_user():
    """Registration returns a valid access token with OWNER role and free tier."""
    from backend.services.auth_service import register

    org = _make_org()
    db = MagicMock()
    # No duplicate user found
    db.query.return_value.filter.return_value.first.return_value = None

    with (
        patch("backend.services.auth_service._create_personal_org", return_value=org),
        patch("backend.services.auth_service._create_refresh_token", return_value="rt-plain"),
    ):
        ctx, access_token, refresh_plain = register(db, "test@example.com", "Password123")

    assert ctx.email == "test@example.com"
    assert ctx.role == "owner"
    assert ctx.tier == "free"
    assert access_token  # non-empty string
    assert refresh_plain == "rt-plain"


def test_register_duplicate_email():
    """Registration with existing email returns 409."""
    from backend.services.auth_service import register
    from fastapi import HTTPException

    existing_user = _make_user()
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = existing_user

    with pytest.raises(HTTPException) as exc_info:
        register(db, "test@example.com", "Password123")

    assert exc_info.value.status_code == 409


def test_register_weak_password():
    """Registration with password < 8 chars raises Pydantic validation error."""
    from api.models.auth_schemas import RegisterRequest
    import pydantic

    with pytest.raises(pydantic.ValidationError):
        RegisterRequest(email="x@x.com", password="short")


# ---------------------------------------------------------------------------
# test_login_success
# ---------------------------------------------------------------------------

def test_login_success():
    """Login with correct credentials returns valid tokens."""
    from backend.services.auth_service import login

    user = _make_user()
    org = _make_org()
    membership = _make_membership(user, org)

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [user, membership]
    db.get.side_effect = lambda model, key: org if model == Organization else None

    with patch("backend.services.auth_service._create_refresh_token", return_value="rt"):
        ctx, access_token, refresh_plain = login(db, "test@example.com", "Password123")

    assert ctx.email == "test@example.com"
    assert ctx.role == "owner"
    assert access_token
    assert refresh_plain == "rt"


def test_login_invalid_password():
    """Login with wrong password returns 401."""
    from backend.services.auth_service import login
    from fastapi import HTTPException

    user = _make_user()
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user

    with pytest.raises(HTTPException) as exc_info:
        login(db, "test@example.com", "WrongPassword!")

    assert exc_info.value.status_code == 401


def test_login_unknown_email():
    """Login with non-existent email returns 401 (no user enumeration)."""
    from backend.services.auth_service import login
    from fastapi import HTTPException

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None  # no user

    with pytest.raises(HTTPException) as exc_info:
        login(db, "ghost@example.com", "Password123")

    assert exc_info.value.status_code == 401


def test_login_inactive_account():
    """Login with deactivated account returns 403."""
    from backend.services.auth_service import login
    from fastapi import HTTPException

    user = _make_user()
    user.is_active = False
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user

    with pytest.raises(HTTPException) as exc_info:
        login(db, "test@example.com", "Password123")

    assert exc_info.value.status_code == 403


# ---------------------------------------------------------------------------
# test_refresh_rotation
# ---------------------------------------------------------------------------

def test_refresh_rotation():
    """Valid refresh token is accepted and a new pair is issued (old revoked)."""
    from backend.services.auth_service import refresh_tokens
    from core.auth import hash_refresh_token

    user = _make_user()
    org = _make_org()
    membership = _make_membership(user, org)

    plaintext = "valid-refresh-token-plain"
    token_hash = hash_refresh_token(plaintext)

    rt = RefreshToken(
        id=uuid.uuid4(),
        user_id=user.id,
        token_hash=token_hash,
        is_revoked=False,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        created_at=datetime.now(timezone.utc),
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [rt, membership]
    db.get.side_effect = lambda model, key: user if model == User else (org if model == Organization else None)

    with patch("backend.services.auth_service._create_refresh_token", return_value="new-rt"):
        ctx, access_token, new_refresh = refresh_tokens(db, plaintext)

    assert rt.is_revoked is True
    assert new_refresh == "new-rt"
    assert access_token


def test_refresh_revoked_token():
    """Reusing a revoked refresh token returns 401."""
    from backend.services.auth_service import refresh_tokens
    from core.auth import hash_refresh_token
    from fastapi import HTTPException

    plaintext = "revoked-token"
    token_hash = hash_refresh_token(plaintext)

    rt = RefreshToken(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        token_hash=token_hash,
        is_revoked=True,  # already revoked
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        created_at=datetime.now(timezone.utc),
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = rt

    with pytest.raises(HTTPException) as exc_info:
        refresh_tokens(db, plaintext)

    assert exc_info.value.status_code == 401


def test_refresh_expired_token():
    """Expired refresh token returns 401."""
    from backend.services.auth_service import refresh_tokens
    from core.auth import hash_refresh_token
    from fastapi import HTTPException

    plaintext = "expired-token"
    token_hash = hash_refresh_token(plaintext)

    rt = RefreshToken(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        token_hash=token_hash,
        is_revoked=False,
        expires_at=datetime.now(timezone.utc) - timedelta(days=1),  # past
        created_at=datetime.now(timezone.utc) - timedelta(days=8),
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = rt

    with pytest.raises(HTTPException) as exc_info:
        refresh_tokens(db, plaintext)

    assert exc_info.value.status_code == 401


# ---------------------------------------------------------------------------
# test_token_expiry — access token validation
# ---------------------------------------------------------------------------

def test_token_expiry():
    """An expired access token raises JWTError on decode."""
    from jose import JWTError
    from core.auth import decode_access_token
    from jose import jwt

    # Create an already-expired token by manipulating payload
    from core.config import get_config
    config = get_config()
    secret = config.jwt_secret or "dev"

    payload = {
        "sub": str(uuid.uuid4()),
        "email": "test@x.com",
        "org_id": None,
        "role": "owner",
        "tier": "free",
        "type": "access",
        "iat": datetime.now(timezone.utc) - timedelta(hours=1),
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1),  # expired
    }
    expired_token = jwt.encode(payload, secret, algorithm="HS256")

    with pytest.raises(JWTError):
        decode_access_token(expired_token)


def test_valid_access_token_round_trip():
    """Access token can be created and decoded correctly."""
    from core.auth import create_access_token, extract_user_context

    user_id = uuid.uuid4()
    org_id = uuid.uuid4()

    token = create_access_token(
        user_id=user_id,
        email="user@test.com",
        org_id=org_id,
        role="owner",
        tier="pro",
    )

    ctx = extract_user_context(token)
    assert ctx.user_id == user_id
    assert ctx.org_id == org_id
    assert ctx.email == "user@test.com"
    assert ctx.role == "owner"
    assert ctx.tier == "pro"


# ---------------------------------------------------------------------------
# test_logout
# ---------------------------------------------------------------------------

def test_logout_revokes_token():
    """Logout revokes the refresh token."""
    from backend.services.auth_service import logout
    from core.auth import hash_refresh_token

    plaintext = "logout-token"
    token_hash = hash_refresh_token(plaintext)

    rt = RefreshToken(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        token_hash=token_hash,
        is_revoked=False,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        created_at=datetime.now(timezone.utc),
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = rt

    logout(db, plaintext)

    assert rt.is_revoked is True
    db.commit.assert_called_once()


def test_logout_idempotent_when_not_found():
    """Logout with unknown token is a no-op (no error)."""
    from backend.services.auth_service import logout

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    logout(db, "nonexistent-token")  # Should not raise
    db.commit.assert_not_called()


# ---------------------------------------------------------------------------
# test_me_endpoint — profile service
# ---------------------------------------------------------------------------

def test_get_profile():
    """get_profile returns user + org data correctly."""
    from backend.services.auth_service import get_profile

    user = _make_user()
    org = _make_org()
    membership = _make_membership(user, org)

    db = MagicMock()
    db.get.side_effect = lambda model, key: user if model == User else (org if model == Organization else None)
    db.query.return_value.filter.return_value.first.return_value = membership

    profile = get_profile(db, user.id)

    assert profile["email"] == user.email
    assert profile["role"] == "owner"
    assert profile["tier"] == "free"
    assert profile["google_linked"] is False


def test_get_profile_not_found():
    """get_profile raises 404 for unknown user_id."""
    from backend.services.auth_service import get_profile
    from fastapi import HTTPException

    db = MagicMock()
    db.get.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        get_profile(db, uuid.uuid4())

    assert exc_info.value.status_code == 404

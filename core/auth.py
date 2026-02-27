"""JWT utilities and password hashing for Phase 23A Identity Layer.

Responsibilities:
  - Password hashing / verification (bcrypt direct — avoids passlib 1.7.4/bcrypt 5.x conflict)
  - Access token creation + decoding (HS256 JWT via python-jose)
  - Refresh token generation + hashing (opaque random token → SHA256)
  - UserContext dataclass carrying resolved identity for request handlers
"""

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import bcrypt as _bcrypt_lib
from jose import JWTError, jwt

from core.config import get_config

# HS256 algorithm — symmetric key, sufficient for single-service JWT
_ALGORITHM = "HS256"

# Token type claim discriminator — prevents access tokens from being
# accepted as refresh tokens and vice versa
_ACCESS_TYPE = "access"

# Fallback secret used ONLY in development/test when JWT_SECRET is not set.
# Never used in production (config validation raises on missing JWT_SECRET).
_DEV_FALLBACK_SECRET = "dev-insecure-jwt-secret-change-before-production"


# --------------------------------------------------------------------------- #
# UserContext — the resolved identity injected into request handlers          #
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class UserContext:
    """Resolved identity for an authenticated request.

    Created by get_current_user() / require_auth() dependencies.
    Injected into route handlers that need identity awareness.
    """
    user_id: uuid.UUID
    email: str
    org_id: uuid.UUID | None
    role: str        # "owner" | "member" | "project_lead" | "org_admin" | "executive"
    tier: str        # "free" | "pro" | "enterprise"


# --------------------------------------------------------------------------- #
# Password helpers                                                             #
# --------------------------------------------------------------------------- #

def hash_password(plaintext: str) -> str:
    """Return bcrypt hash of the plaintext password (bcrypt direct, no passlib)."""
    hashed_bytes = _bcrypt_lib.hashpw(plaintext.encode("utf-8"), _bcrypt_lib.gensalt())
    return hashed_bytes.decode("utf-8")


def verify_password(plaintext: str, hashed: str) -> bool:
    """Return True if plaintext matches the bcrypt hash."""
    return _bcrypt_lib.checkpw(plaintext.encode("utf-8"), hashed.encode("utf-8"))


# --------------------------------------------------------------------------- #
# JWT access token                                                             #
# --------------------------------------------------------------------------- #

def create_access_token(
    user_id: uuid.UUID,
    email: str,
    org_id: uuid.UUID | None,
    role: str,
    tier: str,
) -> str:
    """Issue a signed HS256 access token.

    Payload:
        sub    — str(user_id)
        email  — user email
        org_id — str(org_id) or None
        role   — org membership role
        tier   — org tier
        type   — "access" (discriminator)
        iat    — issued-at UTC timestamp
        exp    — expiry UTC timestamp
    """
    config = get_config()
    secret = config.jwt_secret or _DEV_FALLBACK_SECRET
    expire_minutes = config.jwt_access_token_expire_minutes

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "email": email,
        "org_id": str(org_id) if org_id else None,
        "role": role,
        "tier": tier,
        "type": _ACCESS_TYPE,
        "iat": now,
        "exp": now + timedelta(minutes=expire_minutes),
    }
    return jwt.encode(payload, secret, algorithm=_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode and validate an access token.

    Returns the raw payload dict on success.

    Raises:
        JWTError: if the token is invalid, expired, or wrong type
    """
    config = get_config()
    secret = config.jwt_secret or _DEV_FALLBACK_SECRET

    payload = jwt.decode(token, secret, algorithms=[_ALGORITHM])

    if payload.get("type") != _ACCESS_TYPE:
        raise JWTError("Invalid token type")

    return payload


def extract_user_context(token: str) -> UserContext:
    """Decode an access token and return a UserContext.

    Raises:
        JWTError: on any validation failure
    """
    payload = decode_access_token(token)

    org_id_raw = payload.get("org_id")
    org_id = uuid.UUID(org_id_raw) if org_id_raw else None

    return UserContext(
        user_id=uuid.UUID(payload["sub"]),
        email=payload["email"],
        org_id=org_id,
        role=payload.get("role", "member"),
        tier=payload.get("tier", "free"),
    )


# --------------------------------------------------------------------------- #
# Refresh token                                                                #
# --------------------------------------------------------------------------- #

def generate_refresh_token() -> tuple[str, str]:
    """Generate a cryptographically secure refresh token.

    Returns:
        (plaintext, token_hash) — store only the hash; send plaintext to client.
    """
    plaintext = secrets.token_urlsafe(48)  # 64-char URL-safe string
    token_hash = _hash_token(plaintext)
    return plaintext, token_hash


def hash_refresh_token(plaintext: str) -> str:
    """Return the SHA-256 hex digest of a plaintext refresh token."""
    return _hash_token(plaintext)


def _hash_token(plaintext: str) -> str:
    return hashlib.sha256(plaintext.encode()).hexdigest()

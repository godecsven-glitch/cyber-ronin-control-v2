"""Complete in-memory authentication with email verification.
Production-ready fallback. DO NOT USE IN PRODUCTION.
"""

import uuid
import secrets
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Optional, Tuple

from core.auth import UserContext, create_access_token, generate_refresh_token, hash_password, verify_password
from backend.services.email_service import get_email_service

logger = logging.getLogger(__name__)

# In-memory storage
_users: Dict[str, dict] = {}
_verification_tokens: Dict[str, str] = {}  # token -> email
_orgs: Dict[str, dict] = {}
_memberships: Dict[str, dict] = {}


def register_user(email: str, password: str, base_url: str = "http://localhost:8080", skip_verification: bool = False) -> Tuple[UserContext, str, str, bool]:
    """Register user with optional email verification."""
    from fastapi import HTTPException, status
    
    email = email.lower().strip()
    
    if email in _users:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )
    
    user_id = uuid.uuid4()
    org_id = uuid.uuid4()
    
    # Create user
    _users[email] = {
        "id": str(user_id),
        "email": email,
        "password_hash": hash_password(password),
        "is_active": True,
        "email_verified": skip_verification,
        "email_verification_token": None,
        "email_verification_sent_at": None,
        "email_verified_at": datetime.now(timezone.utc).isoformat() if skip_verification else None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    
    # Create org
    _orgs[str(org_id)] = {
        "id": str(org_id),
        "name": f"{email.split('@')[0]}'s Org",
        "tier": "free",
    }
    
    # Create membership
    _memberships[str(user_id)] = {
        "user_id": str(user_id),
        "org_id": str(org_id),
        "role": "owner",
    }
    
    verification_sent = False
    
    # Send verification email if not skipped
    if not skip_verification:
        try:
            token = secrets.token_urlsafe(32)
            _verification_tokens[token] = email
            _users[email]["email_verification_token"] = token
            _users[email]["email_verification_sent_at"] = datetime.now(timezone.utc).isoformat()
            
            email_service = get_email_service()
            email_service.send_verification_email(email, token, base_url)
            verification_sent = True
            logger.info(f"Verification email sent to {email}")
        except Exception as e:
            logger.error(f"Failed to send verification email: {e}")
    
    # Create tokens
    ctx = UserContext(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role="owner",
        tier="free",
    )
    
    access_token = create_access_token(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role="owner",
        tier="free",
    )
    
    refresh_plain, _ = generate_refresh_token()
    
    return ctx, access_token, refresh_plain, verification_sent


def verify_email_token(token: str) -> bool:
    """Verify email with token."""
    email = _verification_tokens.get(token)
    if not email:
        return False
    
    user = _users.get(email)
    if not user:
        return False
    
    # Check token age (24 hours)
    sent_at = user.get("email_verification_sent_at")
    if sent_at:
        sent_time = datetime.fromisoformat(sent_at)
        if datetime.now(timezone.utc) - sent_time > timedelta(hours=24):
            return False
    
    user["email_verified"] = True
    user["email_verified_at"] = datetime.now(timezone.utc).isoformat()
    user["email_verification_token"] = None
    del _verification_tokens[token]
    
    return True


def resend_verification(email: str, base_url: str = "http://localhost:8080") -> bool:
    """Resend verification email."""
    email = email.lower().strip()
    user = _users.get(email)
    
    if not user:
        return True  # Don't reveal if user exists
    
    if user["email_verified"]:
        return True
    
    # Check rate limit (60 seconds)
    sent_at = user.get("email_verification_sent_at")
    if sent_at:
        sent_time = datetime.fromisoformat(sent_at)
        if datetime.now(timezone.utc) - sent_time < timedelta(seconds=60):
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Please wait before requesting another verification email.",
            )
    
    # Generate new token
    token = secrets.token_urlsafe(32)
    _verification_tokens[token] = email
    user["email_verification_token"] = token
    user["email_verification_sent_at"] = datetime.now(timezone.utc).isoformat()
    
    try:
        email_service = get_email_service()
        email_service.send_verification_email(email, token, base_url)
        return True
    except Exception as e:
        logger.error(f"Failed to resend verification: {e}")
        return True


def login_user(email: str, password: str) -> Tuple[UserContext, str, str]:
    """Login user from memory."""
    from fastapi import HTTPException, status
    
    email = email.lower().strip()
    user = _users.get(email)
    
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    
    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )
    
    user_id = uuid.UUID(user["id"])
    membership = _memberships.get(user["id"])
    org_id = uuid.UUID(membership["org_id"]) if membership else None
    
    ctx = UserContext(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role=membership["role"] if membership else "member",
        tier="free",
    )
    
    access_token = create_access_token(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role=membership["role"] if membership else "member",
        tier="free",
    )
    
    refresh_plain, _ = generate_refresh_token()
    
    return ctx, access_token, refresh_plain


def google_auth_user(google_sub: str, email: str) -> Tuple[UserContext, str, str]:
    """Google OAuth - creates or logs in user."""
    email = email.lower().strip()
    
    # Find user by email
    user = None
    for u in _users.values():
        if u["email"] == email:
            user = u
            break
    
    if user:
        user_id = uuid.UUID(user["id"])
    else:
        # Create new user
        user_id = uuid.uuid4()
        org_id = uuid.uuid4()
        
        _users[email] = {
            "id": str(user_id),
            "email": email,
            "password_hash": None,
            "is_active": True,
            "email_verified": True,  # Google verifies emails
            "email_verification_token": None,
            "email_verification_sent_at": None,
            "email_verified_at": datetime.now(timezone.utc).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        
        _orgs[str(org_id)] = {
            "id": str(org_id),
            "name": f"{email.split('@')[0]}'s Org",
            "tier": "free",
        }
        
        _memberships[str(user_id)] = {
            "user_id": str(user_id),
            "org_id": str(org_id),
            "role": "owner",
        }
    
    membership = _memberships.get(str(user_id))
    org_id = uuid.UUID(membership["org_id"]) if membership else None
    
    ctx = UserContext(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role=membership["role"] if membership else "owner",
        tier="free",
    )
    
    access_token = create_access_token(
        user_id=user_id,
        email=email,
        org_id=org_id,
        role=membership["role"] if membership else "owner",
        tier="free",
    )
    
    refresh_plain, _ = generate_refresh_token()
    
    return ctx, access_token, refresh_plain


def get_user_profile(user_id: uuid.UUID) -> Optional[dict]:
    """Get user profile."""
    for email, user in _users.items():
        if user["id"] == str(user_id):
            membership = _memberships.get(user["id"])
            org = _orgs.get(membership["org_id"]) if membership else None
            
            return {
                "user_id": user_id,
                "email": email,
                "org_id": uuid.UUID(membership["org_id"]) if membership else None,
                "org_name": org["name"] if org else None,
                "role": membership["role"] if membership else "member",
                "tier": org["tier"] if org else "free",
                "google_linked": user["password_hash"] is None,
                "email_verified": user.get("email_verified", True),
                "created_at_utc": datetime.now(timezone.utc),
            }
    return None


def get_verification_status(user_id: uuid.UUID) -> Optional[dict]:
    """Get email verification status."""
    for email, user in _users.items():
        if user["id"] == str(user_id):
            return {
                "email": email,
                "email_verified": user.get("email_verified", False),
                "verification_sent_at": user.get("email_verification_sent_at"),
                "verified_at": user.get("email_verified_at"),
            }
    return None

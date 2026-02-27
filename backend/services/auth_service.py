"""Auth service — registration, login, token refresh, Google OAuth, logout, email verification.

All database operations go through this service.
Routes call this; routes never touch DB models directly.

Responsibilities:
  register()              — email+password register → auto-org → JWT issue
  login()                 — email+password → JWT issue
  refresh_tokens()        — rotate refresh token → new JWT pair
  logout()                — revoke refresh token
  google_auth()           — Google OAuth ID token → create/login user → JWT issue
  get_profile()           — load user + org for profile endpoint
  verify_email()          — verify email with token
  resend_verification()   — resend verification email
  require_verified()      — check if user email is verified
"""

import logging
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.services import audit_service
from backend.services.email_service import get_email_service
from core.auth import (
    UserContext,
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from core.config import get_config
from database.models import OrgMember, Organization, RefreshToken, User

logger = logging.getLogger(__name__)

# Default tier for auto-created personal orgs
_DEFAULT_ORG_TIER = "free"


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

def register(db: Session, email: str, password: str) -> tuple[UserContext, str, str]:
    """Register a new user with email + password.

    Steps:
      1. Validate uniqueness
      2. Hash password
      3. Create user
      4. Auto-create personal org (free tier)
      5. Create OWNER membership
      6. Issue access + refresh tokens

    Returns:
        (UserContext, access_token, refresh_token_plaintext)

    Raises:
        HTTPException 409: email already registered
    """
    email = email.lower().strip()

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    # Create user
    user = User(
        email=email,
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(user)
    db.flush()  # get user.id before org creation

    # Auto-create personal org
    org = _create_personal_org(db, user)

    # Create OWNER membership
    membership = OrgMember(
        org_id=org.id,
        user_id=str(user.id),
        role="owner",
    )
    db.add(membership)
    db.flush()

    # Audit: initial owner role created (actor_id=None — system-initiated on registration)
    audit_service.log_event(
        db,
        org_id=org.id,
        actor_id=None,
        action_type="ROLE_CHANGED",
        entity_type="ORG_MEMBER",
        entity_id=membership.id,
        metadata={"old_role": None, "new_role": "owner"},
    )

    db.commit()
    db.refresh(user)
    db.refresh(org)

    # Issue tokens
    ctx = UserContext(
        user_id=user.id,
        email=user.email,
        org_id=org.id,
        role="owner",
        tier=org.tier,
    )
    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        org_id=org.id,
        role="owner",
        tier=org.tier,
    )
    refresh_plain = _create_refresh_token(db, user.id)

    return ctx, access_token, refresh_plain


# ---------------------------------------------------------------------------
# Email Login
# ---------------------------------------------------------------------------

def login(db: Session, email: str, password: str) -> tuple[UserContext, str, str]:
    """Authenticate via email + password.

    Returns:
        (UserContext, access_token, refresh_token_plaintext)

    Raises:
        HTTPException 401: invalid credentials
        HTTPException 403: account inactive
    """
    email = email.lower().strip()

    user = db.query(User).filter(User.email == email).first()

    # Constant-time check to prevent user enumeration
    if not user or not user.password_hash or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )

    ctx, access_token, refresh_plain = _issue_tokens_for_user(db, user)
    return ctx, access_token, refresh_plain


# ---------------------------------------------------------------------------
# Token Refresh (rotating)
# ---------------------------------------------------------------------------

def refresh_tokens(
    db: Session, refresh_token_plain: str
) -> tuple[UserContext, str, str]:
    """Rotate refresh token and issue new access + refresh token pair.

    Steps:
      1. Hash the provided plaintext token
      2. Look up in DB — must exist, not revoked, not expired
      3. Revoke old token (mark is_revoked=True)
      4. Issue new token pair

    Returns:
        (UserContext, new_access_token, new_refresh_token_plaintext)

    Raises:
        HTTPException 401: token invalid, revoked, or expired
    """
    token_hash = hash_refresh_token(refresh_token_plain)

    rt = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()

    if rt is None or rt.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or has been revoked.",
        )

    if rt.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired.",
        )

    # Revoke old token
    rt.is_revoked = True
    db.flush()

    user = db.get(User, rt.user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive.",
        )

    ctx, access_token, new_refresh_plain = _issue_tokens_for_user(db, user)
    db.commit()
    return ctx, access_token, new_refresh_plain


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

def logout(db: Session, refresh_token_plain: str) -> None:
    """Revoke refresh token on logout.

    Silently succeeds if token not found (idempotent).
    """
    token_hash = hash_refresh_token(refresh_token_plain)
    rt = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
    if rt and not rt.is_revoked:
        rt.is_revoked = True
        db.commit()


# ---------------------------------------------------------------------------
# Google OAuth
# ---------------------------------------------------------------------------

def google_auth(
    db: Session,
    google_sub: str,
    email: str,
) -> tuple[UserContext, str, str]:
    """Create or login a user from a verified Google ID token.

    If user exists:
      - If google_sub not set, attach it (account linking)
    If new user:
      - Create user (no password_hash)
      - Auto-create personal org + OWNER membership

    Returns:
        (UserContext, access_token, refresh_token_plaintext)
    """
    email = email.lower().strip()

    # Lookup by google_sub first, then by email
    user = db.query(User).filter(User.google_sub == google_sub).first()
    if user is None:
        user = db.query(User).filter(User.email == email).first()

    if user is not None:
        # Existing user — attach google_sub if missing
        if user.google_sub is None:
            user.google_sub = google_sub
            # Mark as verified since Google verifies emails
            if not user.email_verified:
                user.email_verified = True
                user.email_verified_at = datetime.now(timezone.utc)
            db.flush()
    else:
        # New user - Google verifies emails, so mark as verified
        user = User(
            email=email,
            google_sub=google_sub,
            is_active=True,
            email_verified=True,  # Google verifies emails
            email_verified_at=datetime.now(timezone.utc),
        )
        db.add(user)
        db.flush()

        org = _create_personal_org(db, user)
        membership = OrgMember(
            org_id=org.id,
            user_id=str(user.id),
            role="owner",
        )
        db.add(membership)
        db.flush()

        # Audit: initial owner role created via Google OAuth (system-initiated)
        audit_service.log_event(
            db,
            org_id=org.id,
            actor_id=None,
            action_type="ROLE_CHANGED",
            entity_type="ORG_MEMBER",
            entity_id=membership.id,
            metadata={"old_role": None, "new_role": "owner"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )

    ctx, access_token, refresh_plain = _issue_tokens_for_user(db, user)
    db.commit()
    return ctx, access_token, refresh_plain


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------

def get_profile(db: Session, user_id: uuid.UUID) -> dict:
    """Return user profile including org + role."""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    membership = (
        db.query(OrgMember)
        .filter(OrgMember.user_id == str(user_id))
        .first()
    )

    org = db.get(Organization, membership.org_id) if membership else None

    return {
        "user_id": user.id,
        "email": user.email,
        "org_id": org.id if org else None,
        "org_name": org.name if org else None,
        "role": membership.role if membership else "member",
        "tier": org.tier if org else "free",
        "google_linked": user.google_sub is not None,
        "email_verified": user.email_verified,
        "created_at_utc": user.created_at_utc,
    }


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _create_personal_org(db: Session, user: User) -> Organization:
    """Create a personal FREE-tier org for a newly registered user."""
    org = Organization(
        name=f"{user.email}'s Org",
        tier=_DEFAULT_ORG_TIER,
        status="active",
    )
    db.add(org)
    db.flush()
    return org


def _issue_tokens_for_user(
    db: Session, user: User
) -> tuple[UserContext, str, str]:
    """Resolve org membership and issue access + refresh tokens.

    If user has no membership, issues tokens with org_id=None, role=member, tier=free.
    """
    membership = (
        db.query(OrgMember)
        .filter(OrgMember.user_id == str(user.id))
        .first()
    )

    if membership:
        org = db.get(Organization, membership.org_id)
        org_id = org.id if org else None
        tier = org.tier if org else "free"
        role = membership.role
    else:
        org_id = None
        tier = "free"
        role = "member"

    ctx = UserContext(
        user_id=user.id,
        email=user.email,
        org_id=org_id,
        role=role,
        tier=tier,
    )
    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        org_id=org_id,
        role=role,
        tier=tier,
    )
    refresh_plain = _create_refresh_token(db, user.id)
    return ctx, access_token, refresh_plain


def _create_refresh_token(db: Session, user_id: uuid.UUID) -> str:
    """Generate a refresh token, store its hash, return plaintext."""
    config = get_config()
    expire_days = config.jwt_refresh_token_expire_days

    plaintext, token_hash = generate_refresh_token()
    rt = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=expire_days),
    )
    db.add(rt)
    db.flush()
    return plaintext


def _generate_verification_token() -> str:
    """Generate a secure email verification token."""
    return secrets.token_urlsafe(32)


# ---------------------------------------------------------------------------
# Email Verification
# ---------------------------------------------------------------------------

def send_verification_email(
    db: Session, 
    user_id: uuid.UUID, 
    base_url: str = "http://localhost:8080"
) -> bool:
    """Generate and send email verification token.
    
    Args:
        db: Database session
        user_id: User ID to send verification for
        base_url: Base URL for verification link
        
    Returns:
        True if email was sent successfully
    """
    user = db.get(User, user_id)
    if user is None:
        return False
    
    # Skip if already verified
    if user.email_verified:
        return True
    
    # Generate new token
    token = _generate_verification_token()
    user.email_verification_token = token
    user.email_verification_sent_at = datetime.now(timezone.utc)
    db.flush()
    
    # Send email
    email_service = get_email_service()
    return email_service.send_verification_email(
        to_email=user.email,
        verification_token=token,
        base_url=base_url,
    )


def verify_email(db: Session, token: str) -> User:
    """Verify a user's email using the verification token.
    
    Args:
        db: Database session
        token: Verification token from email
        
    Returns:
        The verified User object
        
    Raises:
        HTTPException 400: Invalid or expired token
    """
    user = db.query(User).filter(User.email_verification_token == token).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token.",
        )
    
    if user.email_verified:
        return user
    
    # Check if token is expired (24 hours)
    if user.email_verification_sent_at:
        token_age = datetime.now(timezone.utc) - user.email_verification_sent_at
        if token_age > timedelta(hours=24):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification token has expired. Please request a new one.",
            )
    
    # Mark as verified
    user.email_verified = True
    user.email_verified_at = datetime.now(timezone.utc)
    user.email_verification_token = None
    db.flush()
    
    # Audit log
    audit_service.log_event(
        db,
        org_id=None,
        actor_id=user.id,
        action_type="EMAIL_VERIFIED",
        entity_type="USER",
        entity_id=user.id,
        metadata={"email": user.email},
    )
    
    return user


def resend_verification_email(
    db: Session, 
    email: str, 
    base_url: str = "http://localhost:8080"
) -> bool:
    """Resend verification email to user.
    
    Args:
        db: Database session
        email: User's email address
        base_url: Base URL for verification link
        
    Returns:
        True if email was sent (or user not found to prevent enumeration)
    """
    email = email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    
    # Return True even if user not found (prevent email enumeration)
    if user is None:
        return True
    
    # Skip if already verified
    if user.email_verified:
        return True
    
    # Rate limit: only allow resend every 60 seconds
    if user.email_verification_sent_at:
        time_since_last = datetime.now(timezone.utc) - user.email_verification_sent_at
        if time_since_last < timedelta(seconds=60):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Please wait before requesting another verification email.",
            )
    
    return send_verification_email(db, user.id, base_url)


def check_email_verified(db: Session, user_id: uuid.UUID) -> bool:
    """Check if a user's email is verified.
    
    Args:
        db: Database session
        user_id: User ID to check
        
    Returns:
        True if email is verified
    """
    user = db.get(User, user_id)
    if user is None:
        return False
    return user.email_verified


# ---------------------------------------------------------------------------
# Modified Registration with Email Verification
# ---------------------------------------------------------------------------

def register_with_verification(
    db: Session, 
    email: str, 
    password: str,
    base_url: str = "http://localhost:8080",
    skip_verification: bool = False,
) -> tuple[UserContext, str, str]:
    """Register a new user with email verification required.
    
    This is an enhanced version of register() that:
    1. Creates the user with email_verified=False
    2. Sends verification email (unless skip_verification=True)
    3. Still issues tokens for immediate access
    
    Args:
        db: Database session
        email: User's email
        password: User's password
        base_url: Base URL for verification link
        skip_verification: If True, mark email as verified immediately (for dev/testing)
        
    Returns:
        (UserContext, access_token, refresh_token_plaintext)
    """
    email = email.lower().strip()

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    # Create user
    user = User(
        email=email,
        password_hash=hash_password(password),
        is_active=True,
        email_verified=skip_verification,  # True if skipping verification
    )
    db.add(user)
    db.flush()

    # Auto-create personal org
    org = _create_personal_org(db, user)

    # Create OWNER membership
    membership = OrgMember(
        org_id=org.id,
        user_id=str(user.id),
        role="owner",
    )
    db.add(membership)
    db.flush()

    # Audit: initial owner role created
    audit_service.log_event(
        db,
        org_id=org.id,
        actor_id=None,
        action_type="ROLE_CHANGED",
        entity_type="ORG_MEMBER",
        entity_id=membership.id,
        metadata={"old_role": None, "new_role": "owner"},
    )
    
    # Send verification email (unless skipped)
    if not skip_verification:
        try:
            send_verification_email(db, user.id, base_url)
        except Exception as e:
            logger.warning(f"Failed to send verification email: {e}")
            # Continue anyway - user can request resend
    else:
        # If skipping, mark verification time
        user.email_verified_at = datetime.now(timezone.utc)
        db.flush()

    db.commit()
    db.refresh(user)
    db.refresh(org)

    # Issue tokens
    ctx = UserContext(
        user_id=user.id,
        email=user.email,
        org_id=org.id,
        role="owner",
        tier=org.tier,
    )
    access_token = create_access_token(
        user_id=user.id,
        email=user.email,
        org_id=org.id,
        role="owner",
        tier=org.tier,
    )
    refresh_plain = _create_refresh_token(db, user.id)

    return ctx, access_token, refresh_plain

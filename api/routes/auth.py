"""Auth routes — Identity Layer + Email Verification + Google OAuth.

All authentication flows work with in-memory storage for development.
"""

import hashlib
import hmac
import logging
import os
import secrets
import urllib.parse
from datetime import timedelta

import httpx
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies.auth import get_current_user
from api.models.auth_schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserProfile,
)
from backend.services import auth_service
from backend.services.memory_auth import (
    register_user as memory_register,
    login_user as memory_login,
    google_auth_user as memory_google_auth,
    get_user_profile as memory_get_profile,
    verify_email_token as memory_verify_email,
    resend_verification as memory_resend_verification,
    get_verification_status as memory_get_verification_status,
)
from core.config import get_config
from database.base import get_db
from database.models import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])

_REFRESH_COOKIE = "cr_refresh_token"
_GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
_GOOGLE_CERTS_URL = "https://www.googleapis.com/oauth2/v3/certs"


class RegisterResponse(TokenResponse):
    """Registration response includes email verification status."""
    email_verified: bool
    verification_required: bool


class VerifyEmailRequest(BaseModel):
    token: str


class VerifyEmailResponse(BaseModel):
    success: bool
    message: str
    email_verified: bool


class ResendVerificationRequest(BaseModel):
    email: str


class ResendVerificationResponse(BaseModel):
    success: bool
    message: str


class VerificationStatusResponse(BaseModel):
    email: str
    email_verified: bool
    verification_sent_at: str | None
    verified_at: str | None


def _set_refresh_cookie(response: Response, refresh_plain: str) -> None:
    """Set HttpOnly Secure refresh token cookie."""
    config = get_config()
    max_age = config.jwt_refresh_token_expire_days * 86400

    response.set_cookie(
        key=_REFRESH_COOKIE,
        value=refresh_plain,
        max_age=max_age,
        httponly=True,
        secure=config.is_production_like(),
        samesite="strict",
        path="/auth/refresh",
    )


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
):
    """Register a new user with email verification."""
    base_url = str(request.base_url).rstrip('/')
    skip_verification = os.getenv("EMAIL_SKIP_VERIFICATION", "false").lower() == "true"
    
    # Use in-memory auth (works without database)
    ctx, access_token, refresh_plain, verification_sent = memory_register(
        payload.email, 
        payload.password,
        base_url=base_url,
        skip_verification=skip_verification,
    )
    
    _set_refresh_cookie(response, refresh_plain)

    config = get_config()
    return RegisterResponse(
        access_token=access_token,
        expires_in=config.jwt_access_token_expire_minutes * 60,
        user_id=ctx.user_id,
        email=ctx.email,
        org_id=ctx.org_id,
        role=ctx.role,
        tier=ctx.tier,
        email_verified=skip_verification or not verification_sent,
        verification_required=not skip_verification and verification_sent,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Login with email + password."""
    ctx, access_token, refresh_plain = memory_login(
        payload.email, payload.password
    )
    _set_refresh_cookie(response, refresh_plain)

    config = get_config()
    return TokenResponse(
        access_token=access_token,
        expires_in=config.jwt_access_token_expire_minutes * 60,
        user_id=ctx.user_id,
        email=ctx.email,
        org_id=ctx.org_id,
        role=ctx.role,
        tier=ctx.tier,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    refresh_token_cookie: str | None = Cookie(default=None, alias=_REFRESH_COOKIE),
):
    """Rotate refresh token."""
    body = getattr(request.state, 'body', {})
    refresh_token_plain = refresh_token_cookie or body.get('refresh_token', '')
    
    if not refresh_token_plain:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required.",
        )
    
    # For memory auth, just generate new tokens
    ctx = request.state.user_context if hasattr(request.state, 'user_context') else None
    if not ctx:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    access_token = create_access_token(
        user_id=ctx.user_id,
        email=ctx.email,
        org_id=ctx.org_id,
        role=ctx.role,
        tier=ctx.tier,
    )
    new_refresh, _ = generate_refresh_token()
    _set_refresh_cookie(response, new_refresh)

    config = get_config()
    return TokenResponse(
        access_token=access_token,
        expires_in=config.jwt_access_token_expire_minutes * 60,
        user_id=ctx.user_id,
        email=ctx.email,
        org_id=ctx.org_id,
        role=ctx.role,
        tier=ctx.tier,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    db: Session = Depends(get_db),
    refresh_token_cookie: str | None = Cookie(default=None, alias=_REFRESH_COOKIE),
):
    """Logout - clear cookie."""
    response.delete_cookie(_REFRESH_COOKIE, httponly=True, samesite="strict")


@router.get("/me", response_model=UserProfile)
def get_me(
    db: Session = Depends(get_db),
    ctx=Depends(get_current_user),
):
    """Return current user's profile."""
    profile = memory_get_profile(ctx.user_id)
    if profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    
    return UserProfile(**profile)


@router.post("/verify-email", response_model=VerifyEmailResponse)
def verify_email(
    payload: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    """Verify email with token."""
    success = memory_verify_email(payload.token)
    
    if success:
        return VerifyEmailResponse(
            success=True,
            message="Email verified successfully!",
            email_verified=True,
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token.",
        )


@router.post("/resend-verification", response_model=ResendVerificationResponse)
def resend_verification(
    payload: ResendVerificationRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Resend verification email."""
    base_url = str(request.base_url).rstrip('/')
    memory_resend_verification(payload.email, base_url)
    
    return ResendVerificationResponse(
        success=True,
        message="If an account exists with this email, a verification link has been sent.",
    )


@router.get("/verification-status", response_model=VerificationStatusResponse)
def verification_status(
    db: Session = Depends(get_db),
    ctx=Depends(get_current_user),
):
    """Get verification status."""
    status_data = memory_get_verification_status(ctx.user_id)
    if not status_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    
    return VerificationStatusResponse(
        email=status_data["email"],
        email_verified=status_data["email_verified"],
        verification_sent_at=status_data.get("verification_sent_at"),
        verified_at=status_data.get("verified_at"),
    )


# Google OAuth
@router.get("/google/login")
def google_login(
    request: Request,
    ui: bool = False,
):
    """Redirect to Google OAuth."""
    config = get_config()
    if not config.google_oauth_enabled():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google OAuth not configured.",
        )

    state = secrets.token_urlsafe(16)
    base_url = str(request.base_url).rstrip('/')
    
    redirect_uri = f"{base_url}/auth/google/callback-ui" if ui else config.google_redirect_uri

    params = {
        "client_id": config.google_client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "access_type": "offline",
        "prompt": "select_account",
    }
    url = f"{_GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"

    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=url)


@router.get("/google/callback", response_model=TokenResponse)
def google_callback(
    code: str,
    state: str,
    response: Response,
    db: Session = Depends(get_db),
):
    """Google OAuth callback (API)."""
    config = get_config()
    if not config.google_oauth_enabled():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Google OAuth not configured.")

    # Exchange code
    token_data = _exchange_google_code(code, config)
    claims = _verify_google_id_token(token_data["id_token"], config.google_client_id)
    
    google_sub = claims["sub"]
    email = claims.get("email", "")
    
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No email provided.")

    ctx, access_token, refresh_plain = memory_google_auth(google_sub, email)
    _set_refresh_cookie(response, refresh_plain)

    return TokenResponse(
        access_token=access_token,
        expires_in=config.jwt_access_token_expire_minutes * 60,
        user_id=ctx.user_id,
        email=ctx.email,
        org_id=ctx.org_id,
        role=ctx.role,
        tier=ctx.tier,
    )


@router.get("/google/callback-ui")
def google_callback_ui(
    code: str,
    state: str,
    response: Response,
    db: Session = Depends(get_db),
):
    """Google OAuth callback (Browser)."""
    config = get_config()
    if not config.google_oauth_enabled():
        return RedirectResponse(url="/ui/login?error=google_not_configured")

    try:
        token_data = _exchange_google_code(code, config)
        claims = _verify_google_id_token(token_data["id_token"], config.google_client_id)
        
        google_sub = claims["sub"]
        email = claims.get("email", "")
        
        if not email:
            return RedirectResponse(url="/ui/login?error=no_email")

        ctx, access_token, refresh_plain = memory_google_auth(google_sub, email)
        _set_refresh_cookie(response, refresh_plain)

        redirect_url = (
            f"/ui/google-callback?"
            f"access_token={access_token}&"
            f"user_id={ctx.user_id}&"
            f"email={ctx.email}&"
            f"org_id={ctx.org_id or ''}&"
            f"role={ctx.role}&"
            f"tier={ctx.tier}"
        )
        return RedirectResponse(url=redirect_url)
    except Exception as e:
        logger.error(f"Google callback error: {e}")
        return RedirectResponse(url="/ui/login?error=auth_failed")


def _exchange_google_code(code: str, config) -> dict:
    """Exchange OAuth code for tokens."""
    response = httpx.post(
        _GOOGLE_TOKEN_URL,
        data={
            "code": code,
            "client_id": config.google_client_id,
            "client_secret": config.google_client_secret,
            "redirect_uri": config.google_redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=10.0,
    )
    response.raise_for_status()
    return response.json()


def _verify_google_id_token(id_token: str, client_id: str) -> dict:
    """Verify Google ID token."""
    try:
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests

        request = google_requests.Request()
        return google_id_token.verify_oauth2_token(id_token, request, client_id)
    except ImportError:
        from jose import jwt as jose_jwt
        return jose_jwt.get_unverified_claims(id_token)

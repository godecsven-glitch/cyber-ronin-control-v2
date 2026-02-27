"""Pydantic schemas for Phase 23A Identity Layer endpoints."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


# ---------------------------------------------------------------------------
# Registration / Login
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "producer@studiocorp.com",
                "password": "SecurePass123!"
            }
        }
    )

    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class LoginRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "producer@studiocorp.com",
                "password": "SecurePass123!"
            }
        }
    )

    email: EmailStr
    password: str


# ---------------------------------------------------------------------------
# Token responses
# ---------------------------------------------------------------------------

class TokenResponse(BaseModel):
    """Returned on successful login / register / token refresh."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 3600,
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "producer@studiocorp.com",
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "role": "admin",
                "tier": "professional"
            }
        }
    )

    access_token: str
    token_type: str = "bearer"
    expires_in: int        # seconds until access token expiry
    user_id: uuid.UUID
    email: str
    org_id: uuid.UUID | None
    role: str
    tier: str


class RefreshRequest(BaseModel):
    """Body for explicit token refresh (alternative to cookie)."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "refresh_token": "dGhpcyBpcyBhIHJlZnJlc2ggdG9rZW4..."
            }
        }
    )

    refresh_token: str


# ---------------------------------------------------------------------------
# User profile
# ---------------------------------------------------------------------------

class UserProfile(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "producer@studiocorp.com",
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "org_name": "Studio Corp Productions",
                "role": "admin",
                "tier": "professional",
                "google_linked": True,
                "email_verified": True,
                "created_at_utc": "2024-01-10T14:30:00Z"
            }
        }
    )

    user_id: uuid.UUID
    email: str
    org_id: uuid.UUID | None
    org_name: str | None
    role: str
    tier: str
    google_linked: bool
    email_verified: bool
    created_at_utc: datetime


# ---------------------------------------------------------------------------
# Org registration response (returned on first signup)
# ---------------------------------------------------------------------------

class OrgCreatedResponse(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "org_id": "550e8400-e29b-41d4-a716-446655440001",
                "org_name": "Studio Corp Productions",
                "tier": "professional",
                "role": "admin"
            }
        }
    )

    org_id: uuid.UUID
    org_name: str
    tier: str
    role: str


# ---------------------------------------------------------------------------
# Google OAuth
# ---------------------------------------------------------------------------

class GoogleCallbackQuery(BaseModel):
    """Query params from Google's redirect back to our callback URL."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": "4/0Adeu5BXlH...",
                "state": "eyJyZWRpcmVjdF91cmkiOiAiaHR0cHM6Ly8uLi4ifQ=="
            }
        }
    )

    code: str
    state: str


# ---------------------------------------------------------------------------
# Error shape (consistent with FastAPI HTTPException detail)
# ---------------------------------------------------------------------------

class AuthError(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "detail": "Invalid credentials or account not found"
            }
        }
    )

    detail: str

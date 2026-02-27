"""Storage settings and Google Drive setup API routes.

Endpoints:
  GET    /storage/settings              — Get current storage configuration
  GET    /storage/google-drive/status   — Get Google Drive setup status
  POST   /storage/google-drive/setup    — Save credentials and setup
  POST   /storage/google-drive/test     — Test connection
  POST   /storage/google-drive/folder   — Create root folder
  DELETE /storage/google-drive          — Disconnect Google Drive
  
  GET    /storage/sync/status           — Get sync status for all documents
  GET    /storage/sync/{doc_id}/status  — Get sync status for single document
  POST   /storage/sync/{doc_id}         — Sync single document
  POST   /storage/sync/all              — Sync all pending documents
  POST   /storage/sync/{doc_id}/force   — Force re-sync document
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies.auth import require_auth
from api.middleware.tier_enforcement import require_tier
from backend.storage.google_drive_setup import gdrive_setup
from backend.storage.manager import StorageManager
from backend.storage.sync_service import sync_service, DocumentSyncService
from database.base import get_db
from database.models import UserDocument

router = APIRouter(
    prefix="/storage",
    tags=["storage"],
    dependencies=[Depends(require_auth), Depends(require_tier)],
)

storage_manager = StorageManager()


# ============================================================================
# Schema Models
# ============================================================================

class StorageSettingsResponse(BaseModel):
    """Current storage configuration."""
    mode: str
    primary: str
    secondary: Optional[str]
    google_drive_available: bool
    google_drive_configured: bool
    google_drive_enabled: bool


class GoogleDriveStatusResponse(BaseModel):
    """Google Drive setup status."""
    available: bool
    configured: bool
    connected: bool
    folder_id: Optional[str]
    folder_url: Optional[str]
    error: Optional[str]
    setup_steps: list[str]


class GoogleDriveSetupRequest(BaseModel):
    """Google Drive credentials setup."""
    credentials_json: str = Field(..., description="Google credentials JSON string")
    create_folder: bool = Field(True, description="Create root folder automatically")
    folder_name: str = Field("Cyber Ronin Documents", description="Name for root folder")


class GoogleDriveTestResponse(BaseModel):
    """Google Drive connection test result."""
    success: bool
    message: str
    can_list_files: Optional[bool] = None


class SyncStatusResponse(BaseModel):
    """Sync status for a document."""
    document_id: str
    title: str
    folder: str
    status: str  # pending, syncing, synced, failed, not_needed
    last_attempt: Optional[str]
    retry_count: int
    external_id: Optional[str]


class SyncAllResponse(BaseModel):
    """Result of sync all operation."""
    total: int
    synced: int
    failed: int
    skipped: int
    details: list[dict]


class SyncStatsResponse(BaseModel):
    """Overall sync statistics."""
    total_tracked: int
    by_status: dict[str, int]
    mode: str
    google_drive_available: bool


# ============================================================================
# Storage Settings
# ============================================================================

@router.get("/settings", response_model=StorageSettingsResponse)
def get_storage_settings() -> StorageSettingsResponse:
    """Get current storage configuration."""
    info = storage_manager.get_storage_info()
    return StorageSettingsResponse(**info)


# ============================================================================
# Google Drive Setup
# ============================================================================

@router.get("/google-drive/status", response_model=GoogleDriveStatusResponse)
def get_google_drive_status() -> GoogleDriveStatusResponse:
    """Get Google Drive setup status and connection info."""
    status = gdrive_setup.get_setup_status()
    return GoogleDriveStatusResponse(**status)


@router.post("/google-drive/setup")
def setup_google_drive(body: GoogleDriveSetupRequest) -> dict:
    """Save Google Drive credentials and optionally create folder."""
    # Save credentials
    result = gdrive_setup.save_credentials(body.credentials_json)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    # Test connection
    test = gdrive_setup.test_connection()
    if not test["success"]:
        # Remove credentials if test fails
        gdrive_setup.delete_credentials()
        raise HTTPException(status_code=400, detail=f"Connection test failed: {test['error']}")
    
    # Create folder if requested
    if body.create_folder:
        folder_result = gdrive_setup.create_folder(body.folder_name)
        if folder_result["success"]:
            return {
                "success": True,
                "message": "Google Drive connected successfully",
                "folder": folder_result
            }
    
    return {
        "success": True,
        "message": "Credentials saved. Connection successful.",
        "test": test
    }


@router.post("/google-drive/test", response_model=GoogleDriveTestResponse)
def test_google_drive_connection() -> GoogleDriveTestResponse:
    """Test Google Drive connection with saved credentials."""
    result = gdrive_setup.test_connection()
    return GoogleDriveTestResponse(**result)


@router.post("/google-drive/folder")
def create_google_drive_folder(name: str = "Cyber Ronin Documents") -> dict:
    """Create a root folder in Google Drive."""
    result = gdrive_setup.create_folder(name)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.delete("/google-drive")
def disconnect_google_drive() -> dict:
    """Disconnect Google Drive and remove credentials."""
    result = gdrive_setup.delete_credentials()
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    return {"success": True, "message": "Google Drive disconnected"}


@router.get("/google-drive/template")
def get_credentials_template() -> dict:
    """Get template for Google Drive credentials file."""
    return {
        "template": gdrive_setup.get_credentials_template(),
        "instructions": [
            "1. Go to https://console.cloud.google.com/",
            "2. Create a new project or select existing",
            "3. Enable Google Drive API (APIs & Services → Library)",
            "4. Create credentials (APIs & Services → Credentials)",
            "5. Choose 'Service Account' for server-to-server access",
            "6. Download JSON key file",
            "7. Share your Google Drive folder with the service account email"
        ]
    }


# ============================================================================
# Sync Operations
# ============================================================================

@router.get("/sync/status", response_model=SyncStatsResponse)
def get_sync_statistics() -> SyncStatsResponse:
    """Get overall sync statistics."""
    stats = sync_service.get_sync_statistics()
    return SyncStatsResponse(**stats)


@router.get("/sync/documents")
def get_all_sync_status(
    db: Session = Depends(get_db),
    status_filter: Optional[str] = None
) -> dict:
    """Get sync status for all documents."""
    result = sync_service.get_all_sync_status(db)
    
    if status_filter:
        result["documents"] = [
            d for d in result["documents"]
            if d["status"] == status_filter
        ]
    
    return result


@router.get("/sync/{doc_id}/status")
def get_document_sync_status(doc_id: str) -> dict:
    """Get sync status for a single document."""
    return sync_service.get_document_sync_status(doc_id)


@router.post("/sync/{doc_id}")
async def sync_single_document(
    doc_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """Sync a single document to secondary storage."""
    result = await sync_service.sync_document(doc_id, db)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error", "Sync failed"))
    return result


@router.post("/sync/{doc_id}/force")
async def force_resync_document(
    doc_id: str,
    db: Session = Depends(get_db)
) -> dict:
    """Force re-sync a document even if already synced."""
    result = await sync_service.force_resync(doc_id, db)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error", "Force sync failed"))
    return result


@router.post("/sync/all", response_model=SyncAllResponse)
async def sync_all_pending(
    max_documents: int = 100,
    db: Session = Depends(get_db)
) -> SyncAllResponse:
    """Sync all pending documents to secondary storage."""
    result = await sync_service.sync_all_pending(db, max_documents)
    return SyncAllResponse(**result)

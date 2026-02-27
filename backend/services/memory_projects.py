"""In-memory project storage for development testing."""

import uuid
from datetime import datetime, timezone, date
from typing import Dict, List, Optional

# In-memory storage
_projects: Dict[str, dict] = {}


def create_project(
    db,
    org_id: uuid.UUID,
    creator_user_id: uuid.UUID,
    name: str,
    production_type: str = "commercial",
    scale: str = "standard",
    client_name: str = "",
    producer_name: str = "",
    notes: str = "",
    internal_code: str = "",
    client_ref_code: str = "",
    production_manager: str = "",
    executive_producer: str = "",
    finance_lead: str = "",
    start_date: date = None,
    target_delivery_date: date = None,
    estimated_duration_days: int = None,
    budget_total: float = None,
    currency: str = "USD",
    confidentiality_level: str = "internal",
) -> dict:
    """Create a project in memory."""
    project_id = uuid.uuid4()
    now = datetime.now(timezone.utc)
    
    project = {
        "id": project_id,
        "org_id": org_id,
        "name": name,
        "production_type": production_type,
        "scale": scale,
        "status": "active",
        "client_name": client_name or None,
        "internal_code": internal_code or None,
        "client_ref_code": client_ref_code or None,
        "producer_name": producer_name or None,
        "production_manager": production_manager or None,
        "executive_producer": executive_producer or None,
        "finance_lead": finance_lead or None,
        "start_date": start_date,
        "target_delivery_date": target_delivery_date,
        "estimated_duration_days": estimated_duration_days,
        "budget_total": budget_total,
        "currency": currency,
        "notes": notes or None,
        "confidentiality_level": confidentiality_level,
        "phases": [],
        "milestones": [],
        "call_sheet_count": 0,
        "created_at": now,
        "updated_at": now,
    }
    
    _projects[str(project_id)] = project
    return project


def list_projects(org_id: uuid.UUID) -> List[dict]:
    """List all projects for an org."""
    return [p for p in _projects.values() if p["org_id"] == org_id]


def get_project(project_id: uuid.UUID) -> Optional[dict]:
    """Get a project by ID."""
    return _projects.get(str(project_id))


def update_project(project_id: uuid.UUID, **kwargs) -> Optional[dict]:
    """Update a project."""
    project = _projects.get(str(project_id))
    if not project:
        return None
    
    for key, value in kwargs.items():
        if value is not None:
            project[key] = value
    
    project["updated_at"] = datetime.now(timezone.utc)
    return project


def delete_project(project_id: uuid.UUID) -> bool:
    """Delete a project."""
    pid = str(project_id)
    if pid in _projects:
        del _projects[pid]
        return True
    return False


def clear_all():
    """Clear all projects (for testing)."""
    _projects.clear()

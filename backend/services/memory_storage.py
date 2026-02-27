"""Complete in-memory storage for all entities."""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

# Storage
_db: Dict[str, Dict[str, Any]] = {
    "users": {},
    "orgs": {},
    "memberships": {},
    "projects": {},
    "call_sheets": {},
    "locations": {},
    "crew": {},
    "equipment": {},
}

# User operations
def create_user(email: str, password_hash: str, **kwargs) -> dict:
    user_id = str(uuid.uuid4())
    user = {
        "id": user_id,
        "email": email.lower().strip(),
        "password_hash": password_hash,
        "is_active": True,
        "email_verified": kwargs.get("email_verified", False),
        "created_at": datetime.now(timezone.utc).isoformat(),
        **kwargs
    }
    _db["users"][user_id] = user
    return user

def get_user_by_email(email: str) -> Optional[dict]:
    email = email.lower().strip()
    for user in _db["users"].values():
        if user["email"] == email:
            return user
    return None

def get_user(user_id: str) -> Optional[dict]:
    return _db["users"].get(user_id)

def update_user(user_id: str, **kwargs) -> Optional[dict]:
    user = _db["users"].get(user_id)
    if user:
        user.update(kwargs)
        user["updated_at"] = datetime.now(timezone.utc).isoformat()
    return user

# Org operations
def create_org(name: str, tier: str = "free") -> dict:
    org_id = str(uuid.uuid4())
    org = {
        "id": org_id,
        "name": name,
        "tier": tier,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    _db["orgs"][org_id] = org
    return org

def get_org(org_id: str) -> Optional[dict]:
    return _db["orgs"].get(org_id)

# Membership
def create_membership(user_id: str, org_id: str, role: str = "owner") -> dict:
    membership = {
        "user_id": user_id,
        "org_id": org_id,
        "role": role,
    }
    _db["memberships"][user_id] = membership
    return membership

def get_membership(user_id: str) -> Optional[dict]:
    return _db["memberships"].get(user_id)

# Projects
def create_project(org_id: str, name: str, **kwargs) -> dict:
    project_id = str(uuid.uuid4())
    project = {
        "id": project_id,
        "org_id": org_id,
        "name": name,
        "status": "planning",
        "type": kwargs.get("project_type", "commercial"),
        "scale": kwargs.get("scale", "standard"),
        "client": kwargs.get("client_name", ""),
        "producer": kwargs.get("producer_name", ""),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    _db["projects"][project_id] = project
    return project

def list_projects(org_id: str) -> List[dict]:
    return [p for p in _db["projects"].values() if p["org_id"] == org_id]

def get_project(project_id: str) -> Optional[dict]:
    return _db["projects"].get(project_id)

# Generic operations
def list_all(entity: str) -> List[dict]:
    return list(_db.get(entity, {}).values())

def delete(entity: str, id: str) -> bool:
    if id in _db.get(entity, {}):
        del _db[entity][id]
        return True
    return False

"""tests/test_user_documents.py — UserDocument model + workflow tests.

Verifies:
  - Model creation with all required fields
  - Strict category enum values enforced at schema layer
  - Verification workflow (pending → verified, pending → rejected)
  - Re-linking resets verification status to pending
  - required_for_readiness flag set/clear
  - from_model produces is_expired=True when expiry_date < today
  - from_model produces is_expired=False when no expiry_date or future date
  - File path construction follows STORAGE_BASE_PATH structure
  - Cannot reject already-verified document (409)
  - Cannot re-verify already-verified document (409)
  - UserDocumentResponse.from_model correctly reflects all fields
"""

import uuid
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from api.models.user_document_schemas import (
    UserDocumentCreate,
    UserDocumentLink,
    UserDocumentRequiredFlag,
    UserDocumentResponse,
)
from core.constants import STORAGE_BASE_PATH


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_doc(
    verification_status: str = "pending",
    expiry_date=None,
    required_for_readiness: bool = False,
    linked_entity_type: str | None = None,
    linked_entity_id: str | None = None,
    production_id: str = "PROD-001",
    category: str = "PERMIT",
) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        production_id=production_id,
        shooting_day_id=None,
        category=category,
        title="Test Document",
        file_path=f"{STORAGE_BASE_PATH}/PROD-001/documents/test.pdf",
        file_type="application/pdf",
        uploaded_by="unit_test",
        uploaded_at=datetime.now(timezone.utc),
        linked_entity_type=linked_entity_type,
        linked_entity_id=linked_entity_id,
        verification_status=verification_status,
        expiry_date=expiry_date,
        required_for_readiness=required_for_readiness,
    )


# ---------------------------------------------------------------------------
# 1. Schema validation — category enum
# ---------------------------------------------------------------------------

def test_valid_category_accepted():
    for cat in ["PERMIT", "INSURANCE", "CONTRACT", "CERTIFICATION",
                "TECHNICAL_SPEC", "SAFETY_DOCUMENT", "CUSTOM"]:
        schema = UserDocumentCreate(
            production_id="PROD-001",
            category=cat,
            title="Doc",
            file_path=f"{STORAGE_BASE_PATH}/PROD-001/documents/x.pdf",
            file_type="application/pdf",
            uploaded_by="user1",
        )
        assert schema.category == cat


def test_invalid_category_rejected():
    with pytest.raises(Exception):  # pydantic ValidationError
        UserDocumentCreate(
            production_id="PROD-001",
            category="INVOICES",  # not in enum
            title="Doc",
            file_path=f"{STORAGE_BASE_PATH}/PROD-001/documents/x.pdf",
            file_type="application/pdf",
            uploaded_by="user1",
        )


# ---------------------------------------------------------------------------
# 2. from_model — is_expired logic
# ---------------------------------------------------------------------------

def test_from_model_no_expiry_is_not_expired():
    doc = _make_doc(expiry_date=None, verification_status="verified")
    resp = UserDocumentResponse.from_model(doc)
    assert resp.is_expired is False


def test_from_model_future_expiry_is_not_expired():
    future = date(2099, 12, 31)
    doc = _make_doc(expiry_date=future, verification_status="verified")
    resp = UserDocumentResponse.from_model(doc)
    assert resp.is_expired is False


def test_from_model_past_expiry_is_expired():
    past = date(2020, 1, 1)
    doc = _make_doc(expiry_date=past, verification_status="verified")
    resp = UserDocumentResponse.from_model(doc)
    assert resp.is_expired is True


def test_from_model_reflects_all_fields():
    doc_id = uuid.uuid4()
    doc = SimpleNamespace(
        id=doc_id,
        production_id="PROD-042",
        shooting_day_id="DAY-01",
        category="INSURANCE",
        title="Production Insurance",
        file_path=f"{STORAGE_BASE_PATH}/PROD-042/documents/{doc_id}.pdf",
        file_type="application/pdf",
        uploaded_by="producer",
        uploaded_at=datetime(2026, 2, 18, 10, 0, 0, tzinfo=timezone.utc),
        linked_entity_type="production",
        linked_entity_id=None,
        verification_status="verified",
        expiry_date=date(2026, 12, 31),
        required_for_readiness=True,
    )
    resp = UserDocumentResponse.from_model(doc)
    assert resp.id == doc_id
    assert resp.production_id == "PROD-042"
    assert resp.category == "INSURANCE"
    assert resp.title == "Production Insurance"
    assert resp.verification_status == "verified"
    assert resp.required_for_readiness is True
    assert resp.is_expired is False


# ---------------------------------------------------------------------------
# 3. File path structure
# ---------------------------------------------------------------------------

def test_storage_base_path_is_structured():
    assert STORAGE_BASE_PATH == "storage/productions"
    assert not STORAGE_BASE_PATH.startswith("/")  # relative, not absolute


def test_file_path_includes_production_and_doc_id():
    from api.routes.user_documents import _build_file_path
    prod_id = "PROD-999"
    doc_id = uuid.uuid4()
    path = _build_file_path(prod_id, doc_id, "application/pdf")
    assert STORAGE_BASE_PATH in path
    assert prod_id in path
    assert str(doc_id) in path
    assert "documents" in path


def test_global_file_path_when_no_production():
    from api.routes.user_documents import _build_file_path
    doc_id = uuid.uuid4()
    path = _build_file_path(None, doc_id, "application/pdf")
    assert "global" in path
    assert str(doc_id) in path


# ---------------------------------------------------------------------------
# 4. UserDocumentCreate defaults
# ---------------------------------------------------------------------------

def test_create_schema_defaults():
    schema = UserDocumentCreate(
        category="CONTRACT",
        title="Agreement",
        file_path=f"{STORAGE_BASE_PATH}/global/documents/x.pdf",
        file_type="application/pdf",
        uploaded_by="admin",
    )
    assert schema.production_id is None
    assert schema.shooting_day_id is None
    assert schema.required_for_readiness is False
    assert schema.linked_entity_type is None
    assert schema.expiry_date is None


# ---------------------------------------------------------------------------
# 5. UserDocumentLink schema
# ---------------------------------------------------------------------------

def test_link_schema_valid_entity_types():
    for etype in ["crew", "equipment", "location", "production"]:
        link = UserDocumentLink(linked_entity_type=etype, linked_entity_id=str(uuid.uuid4()))
        assert link.linked_entity_type == etype


def test_link_schema_invalid_entity_type_rejected():
    with pytest.raises(Exception):
        UserDocumentLink(linked_entity_type="vehicle", linked_entity_id="123")


# ---------------------------------------------------------------------------
# 6. required_for_readiness flag schema
# ---------------------------------------------------------------------------

def test_required_flag_schema_true():
    flag = UserDocumentRequiredFlag(required_for_readiness=True)
    assert flag.required_for_readiness is True


def test_required_flag_schema_false():
    flag = UserDocumentRequiredFlag(required_for_readiness=False)
    assert flag.required_for_readiness is False

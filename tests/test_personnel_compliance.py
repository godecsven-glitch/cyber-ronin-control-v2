"""tests/test_personnel_compliance.py — Personnel certification compliance scoring tests.

Verifies that crew member certification compliance penalties are correctly
applied within score_contracts() when user_docs are provided.

All formulas sourced from core/constants.py. No magic numbers here.

Test cases:
  - No documents_required → no compliance penalty (baseline unchanged)
  - documents_required=True + verified non-expired cert → no penalty
  - documents_required=True + no cert at all → COMPLIANCE_CREW_DOC_PENALTY
  - documents_required=True + expired cert → partial penalty (EXPIRED_MULTIPLIER)
  - documents_required=True + rejected cert → partial penalty (link exists)
  - Multiple crew members missing certs → cumulative penalty
  - Compliance penalty capped at MAX_CREW_COMPLIANCE_PENALTY
  - Compliance does not push contract score below 0
  - user_docs=None → original behavior unchanged
  - Readiness engine passes crew docs to score_contracts
  - UserDocument model has documents_required field on CrewMember
  - UserDocument model has custom_role field on CrewMember
"""

import uuid
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from backend.services.validation_engine import ValidationEngine
from core.constants import (
    COMPLIANCE_CREW_DOC_PENALTY,
    COMPLIANCE_EXPIRED_MULTIPLIER,
    MAX_CREW_COMPLIANCE_PENALTY,
)

TODAY = date.today()
FUTURE = TODAY + timedelta(days=365)
PAST = TODAY - timedelta(days=1)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _crew(
    contract_signed: bool = True,
    documents_required: bool = False,
) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid.uuid4(),
        contract_signed=contract_signed,
        documents_required=documents_required,
        department="camera",
        is_department_head=False,
    )


def _cert_doc(
    entity_id: str,
    verification_status: str = "verified",
    expiry_date=None,
) -> SimpleNamespace:
    return SimpleNamespace(
        linked_entity_type="crew",
        linked_entity_id=entity_id,
        verification_status=verification_status,
        expiry_date=expiry_date,
    )


validator = ValidationEngine()


# ---------------------------------------------------------------------------
# 1. No documents_required — no compliance effect
# ---------------------------------------------------------------------------

def test_no_docs_required_no_penalty():
    """Crew with documents_required=False → no compliance penalty on contract score."""
    crew = [_crew(contract_signed=True, documents_required=False)]
    score = validator.score_contracts(crew, user_docs=[])
    assert score == 100.0


# ---------------------------------------------------------------------------
# 2. Verified non-expired cert → no penalty
# ---------------------------------------------------------------------------

def test_verified_cert_no_penalty():
    """Verified cert with future expiry → no compliance penalty."""
    member = _crew(documents_required=True)
    certs = [_cert_doc(str(member.id), verification_status="verified", expiry_date=FUTURE)]
    score = validator.score_contracts([member], user_docs=certs)
    assert score == 100.0


def test_verified_no_expiry_cert_no_penalty():
    """Verified cert with no expiry → no penalty (permanent credentials)."""
    member = _crew(documents_required=True)
    certs = [_cert_doc(str(member.id), verification_status="verified", expiry_date=None)]
    score = validator.score_contracts([member], user_docs=certs)
    assert score == 100.0


# ---------------------------------------------------------------------------
# 3. Missing cert — full penalty
# ---------------------------------------------------------------------------

def test_missing_cert_full_penalty():
    """documents_required=True + no cert → COMPLIANCE_CREW_DOC_PENALTY deducted."""
    member = _crew(contract_signed=True, documents_required=True)
    score = validator.score_contracts([member], user_docs=[])
    # contract score before compliance = 100 (all signed)
    expected = max(0.0, 100.0 - COMPLIANCE_CREW_DOC_PENALTY)
    assert score == round(expected, 2)


# ---------------------------------------------------------------------------
# 4. Expired cert — partial penalty
# ---------------------------------------------------------------------------

def test_expired_cert_partial_penalty():
    """Expired cert → half of full penalty."""
    member = _crew(documents_required=True)
    certs = [_cert_doc(str(member.id), verification_status="verified", expiry_date=PAST)]
    score = validator.score_contracts([member], user_docs=certs)
    expected = max(0.0, 100.0 - (COMPLIANCE_CREW_DOC_PENALTY * COMPLIANCE_EXPIRED_MULTIPLIER))
    assert score == round(expected, 2)


# ---------------------------------------------------------------------------
# 5. Rejected cert — partial penalty (doc exists but invalid)
# ---------------------------------------------------------------------------

def test_rejected_cert_partial_penalty():
    """Rejected cert: doc linked but not verified → expired multiplier applied."""
    member = _crew(documents_required=True)
    certs = [_cert_doc(str(member.id), verification_status="rejected", expiry_date=FUTURE)]
    score = validator.score_contracts([member], user_docs=certs)
    # rejected doc exists (linked is not empty) → expired multiplier
    expected = max(0.0, 100.0 - (COMPLIANCE_CREW_DOC_PENALTY * COMPLIANCE_EXPIRED_MULTIPLIER))
    assert score == round(expected, 2)


# ---------------------------------------------------------------------------
# 6. Multiple crew members missing — cumulative (up to cap)
# ---------------------------------------------------------------------------

def test_two_members_missing_certs_cumulative():
    """Two crew members without required certs → 2x penalty (if below cap)."""
    crew = [
        _crew(documents_required=True),
        _crew(documents_required=True),
    ]
    score = validator.score_contracts(crew, user_docs=[])
    expected = max(0.0, 100.0 - 2 * COMPLIANCE_CREW_DOC_PENALTY)
    assert score == round(expected, 2)


def test_compliance_penalty_capped_at_max():
    """Many members missing certs → capped at MAX_CREW_COMPLIANCE_PENALTY."""
    # 5 members × 10 = 50 penalty, cap = 30
    crew = [_crew(documents_required=True) for _ in range(5)]
    score = validator.score_contracts(crew, user_docs=[])
    # base = 100 (all signed), penalty = min(50, 30) = 30
    expected = max(0.0, 100.0 - MAX_CREW_COMPLIANCE_PENALTY)
    assert score == round(expected, 2)


# ---------------------------------------------------------------------------
# 7. Score floor
# ---------------------------------------------------------------------------

def test_compliance_does_not_push_below_zero():
    """Contract score cannot go below 0.0 with compliance penalty."""
    # 0% signed + max compliance penalty
    crew = [_crew(contract_signed=False, documents_required=True) for _ in range(10)]
    score = validator.score_contracts(crew, user_docs=[])
    assert score >= 0.0


# ---------------------------------------------------------------------------
# 8. user_docs=None — original behavior
# ---------------------------------------------------------------------------

def test_user_docs_none_skips_compliance():
    """When user_docs=None, compliance logic is not applied."""
    member = _crew(documents_required=True)
    score_none = validator.score_contracts([member], user_docs=None)
    score_empty = validator.score_contracts([member], user_docs=[])
    # None → no compliance check → 100 (all signed)
    # empty → missing cert penalty → lower
    assert score_none == 100.0
    assert score_empty < score_none


# ---------------------------------------------------------------------------
# 9. Contract score + compliance together (unsigned + missing cert)
# ---------------------------------------------------------------------------

def test_unsigned_contract_and_missing_cert_compound():
    """Unsigned contract reduces base score; missing cert compounds via compliance."""
    member_unsigned_with_cert_req = _crew(contract_signed=False, documents_required=True)
    member_signed_no_cert_req = _crew(contract_signed=True, documents_required=False)
    crew = [member_unsigned_with_cert_req, member_signed_no_cert_req]

    score = validator.score_contracts(crew, user_docs=[])
    # base: 1/2 signed = 50.0
    # compliance: 1 member missing cert → COMPLIANCE_CREW_DOC_PENALTY
    expected = max(0.0, 50.0 - COMPLIANCE_CREW_DOC_PENALTY)
    assert score == round(expected, 2)


# ---------------------------------------------------------------------------
# 10. CrewMember model extensions exist
# ---------------------------------------------------------------------------

def test_crew_member_has_documents_required_field():
    """CrewMember model must have documents_required field."""
    from database.models import CrewMember
    assert hasattr(CrewMember, "documents_required")


def test_crew_member_has_certification_expiry_field():
    """CrewMember model must have certification_expiry field."""
    from database.models import CrewMember
    assert hasattr(CrewMember, "certification_expiry")


def test_crew_member_has_custom_role_field():
    """CrewMember model must have custom_role field."""
    from database.models import CrewMember
    assert hasattr(CrewMember, "custom_role")


# ---------------------------------------------------------------------------
# 11. Equipment model extensions exist
# ---------------------------------------------------------------------------

def test_equipment_has_documentation_required_field():
    """Equipment model must have documentation_required field."""
    from database.models import Equipment
    assert hasattr(Equipment, "documentation_required")


def test_equipment_has_serial_number_field():
    """Equipment model must have serial_number field."""
    from database.models import Equipment
    assert hasattr(Equipment, "serial_number")


def test_equipment_has_owner_field():
    """Equipment model must have owner field."""
    from database.models import Equipment
    assert hasattr(Equipment, "owner")


def test_equipment_has_compliance_status_field():
    """Equipment model must have compliance_status field."""
    from database.models import Equipment
    assert hasattr(Equipment, "compliance_status")


# ---------------------------------------------------------------------------
# 12. UserDocument model exists with required fields
# ---------------------------------------------------------------------------

def test_user_document_model_exists():
    """UserDocument ORM model must be importable."""
    from database.models import UserDocument
    assert UserDocument is not None


def test_user_document_has_required_fields():
    """UserDocument model must have all required fields."""
    from database.models import UserDocument
    required_attrs = [
        "id", "production_id", "shooting_day_id", "category", "title",
        "file_path", "file_type", "uploaded_by", "uploaded_at",
        "linked_entity_type", "linked_entity_id",
        "verification_status", "expiry_date", "required_for_readiness",
    ]
    for attr in required_attrs:
        assert hasattr(UserDocument, attr), f"UserDocument missing field: {attr}"


# ---------------------------------------------------------------------------
# 13. Readiness Engine — user doc compliance as blocking issue
# ---------------------------------------------------------------------------

def test_readiness_engine_required_doc_blocking_issue():
    """Missing required production document appears as blocking issue in ReadinessResult."""
    from backend.services.readiness_engine import ReadinessEngine

    engine = ReadinessEngine()

    mock_call_sheet = MagicMock()
    mock_call_sheet.crew = []
    mock_call_sheet.equipment = []
    mock_call_sheet.risks = []
    mock_call_sheet.location = None
    mock_call_sheet.budget_total = None
    mock_call_sheet.budget_spent = None
    mock_call_sheet.override_flag = False
    mock_call_sheet.production_id = "PROD-COMPLIANCE-REQUIRED"

    # A production-level required doc that is still pending
    pending_doc = SimpleNamespace(
        production_id="PROD-COMPLIANCE-REQUIRED",
        linked_entity_type=None,
        linked_entity_id=None,
        verification_status="pending",
        expiry_date=None,
        required_for_readiness=True,
    )

    # Attach production required docs to call_sheet for ReadinessEngine
    mock_call_sheet._entity_docs = []
    mock_call_sheet._production_required_docs = [pending_doc]

    mock_db = MagicMock()
    mock_db.get.return_value = mock_call_sheet

    result = engine.calculate(mock_db, uuid.uuid4())

    blocking = result.blocking_issues
    assert any("missing_required_documents" in b for b in blocking), (
        f"Expected blocking issue for missing required doc, got: {blocking}"
    )


def test_readiness_engine_verified_required_doc_no_blocking():
    """Verified required production document does NOT appear as blocking issue."""
    from backend.services.readiness_engine import ReadinessEngine

    engine = ReadinessEngine()

    mock_call_sheet = MagicMock()
    mock_call_sheet.crew = []
    mock_call_sheet.equipment = []
    mock_call_sheet.risks = []
    mock_call_sheet.location = None
    mock_call_sheet.budget_total = None
    mock_call_sheet.budget_spent = None
    mock_call_sheet.override_flag = False
    mock_call_sheet.production_id = "PROD-VERIFIED"

    verified_doc = SimpleNamespace(
        production_id="PROD-VERIFIED",
        linked_entity_type=None,
        linked_entity_id=None,
        verification_status="verified",
        expiry_date=None,
        required_for_readiness=True,
    )

    mock_db = MagicMock()
    mock_db.get.return_value = mock_call_sheet
    mock_db.query.return_value.filter.return_value.all.return_value = [verified_doc]

    result = engine.calculate(mock_db, uuid.uuid4())

    assert not any("missing_required_documents" in b for b in result.blocking_issues)

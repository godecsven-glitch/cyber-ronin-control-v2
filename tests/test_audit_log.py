"""Tests for Phase 23D — Audit Log.

Coverage:
  1.  audit_service.log_event() inserts AuditLog into session
  2.  log_event() propagates flush errors (never swallows)
  3.  log_event() uses empty dict when metadata=None
  4.  log_event() accepts actor_id=None (system action)
  5.  audit_service has no update or delete function
  6.  call_sheet_service.publish() emits PROJECT_READINESS_SNAPSHOT_CREATED
  7.  publish() skips audit when call sheet has no org_id
  8.  auth_service.register() emits ROLE_CHANGED audit
  9.  auth_service.google_auth() new user emits ROLE_CHANGED audit
  10. archive_user_document route emits DOCUMENT_ARCHIVED audit
  11. verify_user_document route emits DOCUMENT_STATUS_CHANGED audit
  12. reject_user_document route emits DOCUMENT_STATUS_CHANGED audit

All tests mock the DB session — no Postgres required.
"""

import inspect
import uuid
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from backend.services import audit_service
from backend.services.call_sheet_service import CallSheetService
from backend.services.readiness_engine import ReadinessResult
from core.constants import READINESS_THRESHOLD
from database.models import AuditLog


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_readiness_result(score: float) -> ReadinessResult:
    return ReadinessResult(
        readiness_score=score,
        is_ready=score >= READINESS_THRESHOLD,
        sub_scores={k: score for k in ("crew", "contract", "location", "equipment", "budget", "risk")},
        computed_at=datetime.now(timezone.utc),
    )


def _make_call_sheet(org_id=None):
    cs = MagicMock()
    cs.id = uuid.uuid4()
    cs.org_id = org_id
    cs.version = 1
    cs.html_content = None
    cs.readiness_snapshot = None
    cs.published = False
    return cs


# ===========================================================================
# 1–5: audit_service unit tests
# ===========================================================================


def test_log_event_adds_audit_log_to_session():
    """log_event() creates an AuditLog and adds it to the DB session."""
    db = MagicMock()
    org_id = uuid.uuid4()
    entity_id = uuid.uuid4()

    audit_service.log_event(
        db,
        org_id=org_id,
        actor_id=None,
        action_type="TEST_ACTION",
        entity_type="TEST_ENTITY",
        entity_id=entity_id,
        metadata={"key": "value"},
    )

    db.add.assert_called_once()
    added = db.add.call_args[0][0]
    assert isinstance(added, AuditLog)
    assert added.org_id == org_id
    assert added.actor_id is None
    assert added.action_type == "TEST_ACTION"
    assert added.entity_type == "TEST_ENTITY"
    assert added.entity_id == entity_id
    assert added.metadata_json == {"key": "value"}
    db.flush.assert_called_once()


def test_log_event_propagates_flush_error():
    """log_event() never swallows exceptions — flush errors bubble up."""
    db = MagicMock()
    db.flush.side_effect = RuntimeError("DB constraint violation")

    with pytest.raises(RuntimeError, match="DB constraint violation"):
        audit_service.log_event(
            db,
            org_id=uuid.uuid4(),
            actor_id=None,
            action_type="TEST_ACTION",
            entity_type="TEST_ENTITY",
            entity_id=uuid.uuid4(),
        )


def test_log_event_uses_empty_dict_when_metadata_none():
    """log_event() stores {} when metadata is not provided."""
    db = MagicMock()

    audit_service.log_event(
        db,
        org_id=uuid.uuid4(),
        actor_id=None,
        action_type="TEST_ACTION",
        entity_type="TEST_ENTITY",
        entity_id=uuid.uuid4(),
        metadata=None,
    )

    added = db.add.call_args[0][0]
    assert added.metadata_json == {}


def test_log_event_accepts_actor_id_none_for_system_actions():
    """actor_id=None is valid and explicitly supported for system events."""
    db = MagicMock()

    audit_service.log_event(
        db,
        org_id=uuid.uuid4(),
        actor_id=None,
        action_type="SYSTEM_ACTION",
        entity_type="ENTITY",
        entity_id=uuid.uuid4(),
    )

    added = db.add.call_args[0][0]
    assert added.actor_id is None


def test_audit_service_has_no_update_or_delete_function():
    """audit_service must not expose any update or delete function.

    The only public function is log_event (insert-only).
    Any 'update_*' or 'delete_*' function would violate the append-only contract.
    """
    public_names = [
        name for name, obj in inspect.getmembers(audit_service)
        if inspect.isfunction(obj) and not name.startswith("_")
    ]
    for name in public_names:
        assert "update" not in name.lower(), f"Unexpected update function in audit_service: {name}"
        assert "delete" not in name.lower(), f"Unexpected delete function in audit_service: {name}"
    assert "log_event" in public_names


# ===========================================================================
# 6–7: call_sheet_service.publish() hook
# ===========================================================================


@patch("backend.services.audit_service.log_event")
def test_publish_emits_project_readiness_snapshot_audit(mock_log):
    """publish() emits PROJECT_READINESS_SNAPSHOT_CREATED when org_id is set."""
    org_id = uuid.uuid4()
    cs = _make_call_sheet(org_id=org_id)

    engine = MagicMock()
    engine.calculate.return_value = _make_readiness_result(82.0)

    monitor = MagicMock()
    service = CallSheetService(readiness_engine=engine, integrity_monitor=monitor)

    db = MagicMock()
    db.get.return_value = cs

    service.publish(db, cs.id)

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "PROJECT_READINESS_SNAPSHOT_CREATED"
    assert kwargs["entity_type"] == "PROJECT"
    assert kwargs["entity_id"] == cs.id
    assert kwargs["org_id"] == org_id
    assert kwargs["actor_id"] is None
    assert kwargs["metadata"]["score"] == 82.0
    assert kwargs["metadata"]["state"] == "GREEN"
    assert kwargs["metadata"]["model_version"] == "v1.0"


@patch("backend.services.audit_service.log_event")
def test_publish_skips_audit_when_no_org_id(mock_log):
    """publish() does not call log_event when the call sheet has no org_id."""
    cs = _make_call_sheet(org_id=None)

    engine = MagicMock()
    engine.calculate.return_value = _make_readiness_result(80.0)

    monitor = MagicMock()
    service = CallSheetService(readiness_engine=engine, integrity_monitor=monitor)

    db = MagicMock()
    db.get.return_value = cs

    service.publish(db, cs.id)

    mock_log.assert_not_called()


# ===========================================================================
# 8–9: auth_service registration hooks
# ===========================================================================


@patch("backend.services.auth_service.create_access_token", return_value="fake-access")
@patch("backend.services.auth_service._create_refresh_token", return_value="fake-refresh")
@patch("backend.services.audit_service.log_event")
def test_register_emits_role_changed_audit(mock_log, _mock_refresh, _mock_access):
    """auth_service.register() emits ROLE_CHANGED with new_role=owner."""
    from backend.services import auth_service

    db = MagicMock()
    # No existing user → proceed with registration
    db.query.return_value.filter.return_value.first.return_value = None

    auth_service.register(db, "newuser@example.com", "SecurePassword1!")

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "ROLE_CHANGED"
    assert kwargs["entity_type"] == "ORG_MEMBER"
    assert kwargs["actor_id"] is None
    assert kwargs["metadata"]["new_role"] == "owner"
    assert kwargs["metadata"]["old_role"] is None


@patch("backend.services.auth_service.create_access_token", return_value="fake-access")
@patch("backend.services.auth_service._create_refresh_token", return_value="fake-refresh")
@patch("backend.services.audit_service.log_event")
def test_google_auth_new_user_emits_role_changed_audit(mock_log, _mock_refresh, _mock_access):
    """auth_service.google_auth() emits ROLE_CHANGED for a new user."""
    from backend.services import auth_service

    db = MagicMock()
    # No existing user by google_sub or email
    db.query.return_value.filter.return_value.first.return_value = None
    db.get.return_value = MagicMock(is_active=True)

    auth_service.google_auth(db, google_sub="google-sub-123", email="google@example.com")

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "ROLE_CHANGED"
    assert kwargs["entity_type"] == "ORG_MEMBER"
    assert kwargs["metadata"]["new_role"] == "owner"


# ===========================================================================
# 10–12: user_documents route hooks (direct handler invocation)
# ===========================================================================


@patch("backend.services.audit_service.log_event")
def test_archive_document_emits_audit_log(mock_log):
    """DELETE /user-documents/{id} sets archived_at and emits DOCUMENT_ARCHIVED."""
    from api.routes.user_documents import archive_user_document

    org_id = uuid.uuid4()
    doc = MagicMock()
    doc.id = uuid.uuid4()
    doc.org_id = org_id
    doc.archived_at = None

    db = MagicMock()
    db.get.return_value = doc

    actor_id = uuid.uuid4()
    ctx = MagicMock()
    ctx.user_id = actor_id

    archive_user_document(
        doc_id=doc.id,
        request=MagicMock(),
        background_tasks=MagicMock(),
        db=db,
        ctx=ctx,
    )

    # archived_at must be set
    assert doc.archived_at is not None

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "DOCUMENT_ARCHIVED"
    assert kwargs["entity_type"] == "DOCUMENT"
    assert kwargs["entity_id"] == doc.id
    assert kwargs["org_id"] == org_id
    assert kwargs["actor_id"] == actor_id


@patch("api.routes.user_documents.UserDocumentResponse.from_model", return_value=MagicMock())
@patch("backend.services.audit_service.log_event")
def test_verify_document_emits_audit_log(mock_log, _mock_from_model):
    """POST /user-documents/{id}/verify emits DOCUMENT_STATUS_CHANGED."""
    from api.routes.user_documents import verify_user_document
    from api.models.user_document_schemas import UserDocumentVerify

    org_id = uuid.uuid4()
    doc = MagicMock()
    doc.id = uuid.uuid4()
    doc.org_id = org_id
    doc.verification_status = "pending"

    db = MagicMock()
    db.get.return_value = doc

    actor_id = uuid.uuid4()
    ctx = MagicMock()
    ctx.user_id = actor_id

    verify_user_document(
        doc_id=doc.id,
        body=UserDocumentVerify(verified_by="auditor@example.com"),
        request=MagicMock(),
        background_tasks=MagicMock(),
        db=db,
        ctx=ctx,
    )

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "DOCUMENT_STATUS_CHANGED"
    assert kwargs["entity_type"] == "DOCUMENT"
    assert kwargs["metadata"]["old_status"] == "pending"
    assert kwargs["metadata"]["new_status"] == "verified"
    assert kwargs["actor_id"] == actor_id


@patch("api.routes.user_documents.UserDocumentResponse.from_model", return_value=MagicMock())
@patch("backend.services.audit_service.log_event")
def test_reject_document_emits_audit_log(mock_log, _mock_from_model):
    """POST /user-documents/{id}/reject emits DOCUMENT_STATUS_CHANGED."""
    from api.routes.user_documents import reject_user_document
    from api.models.user_document_schemas import UserDocumentReject

    org_id = uuid.uuid4()
    doc = MagicMock()
    doc.id = uuid.uuid4()
    doc.org_id = org_id
    doc.verification_status = "pending"

    db = MagicMock()
    db.get.return_value = doc

    actor_id = uuid.uuid4()
    ctx = MagicMock()
    ctx.user_id = actor_id

    reject_user_document(
        doc_id=doc.id,
        body=UserDocumentReject(reason="Missing signature", rejected_by="auditor@example.com"),
        request=MagicMock(),
        background_tasks=MagicMock(),
        db=db,
        ctx=ctx,
    )

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "DOCUMENT_STATUS_CHANGED"
    assert kwargs["metadata"]["old_status"] == "pending"
    assert kwargs["metadata"]["new_status"] == "rejected"
    assert kwargs["actor_id"] == actor_id

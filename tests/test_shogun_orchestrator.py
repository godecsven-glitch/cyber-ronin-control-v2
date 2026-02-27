"""Tests for Phase 24 — SHOGUN Orchestrator.

Coverage (13 tests):

Orchestration flow:
  1.  Package contains all 5 domains (TECHNICAL, CREATIVE, LOGISTICS, FINANCE, COMMUNICATION)
  2.  Exactly 4 domain specialists run in parallel (KAITO, HANA, RYU, AKIRA)
  3.  AIKO runs after reconciliation (receives resolved tensions + risk matrix)
  4.  Reasoning ID is a unique UUID per run
  5.  db.commit() called exactly once
  6.  Audit event emitted with SHOGUN_PRODUCTION_PACKAGE_CREATED action_type
  7.  Audit metadata includes complexity, archetype, tension_count
  8.  Agent exception results in degraded DomainOutput (not crash)
  9.  Tensions collected from all domain outputs
  10. Resolutions applied before AIKO receives package

Route / permission:
  11. Cross-org access rejected with 403
  12. Package total_tensions equals count of unique tensions across all agents
  13. Each agent called exactly once (no recursion)

All tests mock agents — no LLM calls, no DB required.
"""

import asyncio
import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, call, patch

import pytest
from fastapi import HTTPException

from api.models.shogun_schemas import (
    DomainOutput,
    ProductionClassification,
    ProductionInput,
    ProductionPackage,
)
from backend.services import shogun_orchestrator


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_input(**kwargs):
    defaults = dict(
        project_name="Test Shoot",
        production_type="DOCUMENTARY",
        scale="STANDARD",
        location="Melbourne, Australia",
        duration_hours=8.0,
        budget=30000.0,
        budget_currency="AUD",
    )
    defaults.update(kwargs)
    return ProductionInput(**defaults)


def _make_domain_output(domain: str, tensions=None, gates=None):
    return DomainOutput(
        domain=domain,
        summary=f"{domain} summary.",
        structured_output={"schedule_density": "MEDIUM"} if domain == "LOGISTICS" else {},
        cross_domain_tensions=tensions or [],
        validation_gates=gates or {"MARGIN_RISK_LEVEL": "LOW"},
        confidence=0.9,
        revision_required=False,
    )


def _make_ctx(role="org_admin", org_id=None):
    ctx = MagicMock()
    ctx.role = role
    ctx.org_id = org_id or uuid.uuid4()
    ctx.user_id = uuid.uuid4()
    return ctx


def _make_db():
    db = MagicMock()
    return db


def _make_classification():
    return ProductionClassification(
        complexity="MEDIUM",
        archetype="RUN_AND_GUN",
        budget_pressure="MEDIUM",
    )


# ---------------------------------------------------------------------------
# Async helper — run coroutines in tests
# ---------------------------------------------------------------------------

def _run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


# ===========================================================================
# 1. Package contains all 5 domains
# ===========================================================================

@pytest.mark.asyncio
async def test_package_contains_all_five_domains():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as mock_kaito,
        patch("backend.services.shogun_orchestrator._hana") as mock_hana,
        patch("backend.services.shogun_orchestrator._ryu") as mock_ryu,
        patch("backend.services.shogun_orchestrator._akira") as mock_akira,
        patch("backend.services.shogun_orchestrator._aiko") as mock_aiko,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        mock_kaito.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        mock_hana.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        mock_ryu.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        mock_akira.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        mock_aiko.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        package = await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    assert isinstance(package, ProductionPackage)
    assert package.technical.domain == "TECHNICAL"
    assert package.creative.domain == "CREATIVE"
    assert package.logistics.domain == "LOGISTICS"
    assert package.finance.domain == "FINANCE"
    assert package.communication.domain == "COMMUNICATION"
    assert package.org_id == org_id
    assert package.model_version == 1


# ===========================================================================
# 2. Exactly 4 domain specialists run (KAITO, HANA, RYU, AKIRA)
# ===========================================================================

@pytest.mark.asyncio
async def test_exactly_4_parallel_specialists_run():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as mock_kaito,
        patch("backend.services.shogun_orchestrator._hana") as mock_hana,
        patch("backend.services.shogun_orchestrator._ryu") as mock_ryu,
        patch("backend.services.shogun_orchestrator._akira") as mock_akira,
        patch("backend.services.shogun_orchestrator._aiko") as mock_aiko,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        mock_kaito.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        mock_hana.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        mock_ryu.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        mock_akira.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        mock_aiko.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    mock_kaito.run.assert_called_once()
    mock_hana.run.assert_called_once()
    mock_ryu.run.assert_called_once()
    mock_akira.run.assert_called_once()


# ===========================================================================
# 3. AIKO runs after reconciliation
# ===========================================================================

@pytest.mark.asyncio
async def test_aiko_runs_after_reconciliation():
    """AIKO's run() must receive a non-None risk_matrix and resolutions list."""
    org_id = uuid.uuid4()
    db = _make_db()
    aiko_call_args = {}

    async def capture_aiko_run(mandate, domain_outputs, risk_matrix, resolutions):
        aiko_call_args["domain_outputs"] = domain_outputs
        aiko_call_args["risk_matrix"] = risk_matrix
        aiko_call_args["resolutions"] = resolutions
        return _make_domain_output("COMMUNICATION")

    with (
        patch("backend.services.shogun_orchestrator._kaito") as mock_kaito,
        patch("backend.services.shogun_orchestrator._hana") as mock_hana,
        patch("backend.services.shogun_orchestrator._ryu") as mock_ryu,
        patch("backend.services.shogun_orchestrator._akira") as mock_akira,
        patch("backend.services.shogun_orchestrator._aiko") as mock_aiko,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        mock_kaito.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        mock_hana.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        mock_ryu.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        mock_akira.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        mock_aiko.run = capture_aiko_run

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    assert "risk_matrix" in aiko_call_args
    assert isinstance(aiko_call_args["risk_matrix"], list)
    assert "resolutions" in aiko_call_args
    assert isinstance(aiko_call_args["resolutions"], list)


# ===========================================================================
# 4. Reasoning ID is a unique UUID per run
# ===========================================================================

@pytest.mark.asyncio
async def test_reasoning_id_is_unique_uuid():
    org_id = uuid.uuid4()

    async def _run_once():
        db = _make_db()
        with (
            patch("backend.services.shogun_orchestrator._kaito") as m_k,
            patch("backend.services.shogun_orchestrator._hana") as m_h,
            patch("backend.services.shogun_orchestrator._ryu") as m_r,
            patch("backend.services.shogun_orchestrator._akira") as m_a,
            patch("backend.services.shogun_orchestrator._aiko") as m_ai,
            patch("backend.services.shogun_orchestrator.log_event"),
        ):
            m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
            m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
            m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
            m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
            m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))
            pkg = await shogun_orchestrator.generate_production_package(
                db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
            )
        return pkg.reasoning_id

    id1 = await _run_once()
    id2 = await _run_once()
    assert id1 != id2


# ===========================================================================
# 5. db.commit() called exactly once
# ===========================================================================

@pytest.mark.asyncio
async def test_db_commit_called_exactly_once():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    db.commit.assert_called_once()


# ===========================================================================
# 6. Audit event emitted with correct action_type
# ===========================================================================

@pytest.mark.asyncio
async def test_audit_event_emitted_with_correct_action_type():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event") as mock_log,
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    mock_log.assert_called_once()
    kwargs = mock_log.call_args.kwargs
    assert kwargs["action_type"] == "SHOGUN_PRODUCTION_PACKAGE_CREATED"
    assert kwargs["entity_type"] == "PRODUCTION_PACKAGE"
    assert kwargs["org_id"] == org_id


# ===========================================================================
# 7. Audit metadata includes key fields
# ===========================================================================

@pytest.mark.asyncio
async def test_audit_metadata_includes_required_fields():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event") as mock_log,
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    metadata = mock_log.call_args.kwargs["metadata"]
    assert "reasoning_id" in metadata
    assert "complexity" in metadata
    assert "archetype" in metadata
    assert "tension_count" in metadata
    assert "margin_risk" in metadata
    assert "model_version" in metadata


# ===========================================================================
# 8. Agent exception → degraded output, not crash
# ===========================================================================

@pytest.mark.asyncio
async def test_agent_exception_returns_degraded_output_not_crash():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        # KAITO raises an exception
        async def failing_run(mandate):
            raise RuntimeError("LLM timeout")

        m_k.run = failing_run
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        package = await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    # Package still returned despite KAITO failure
    assert package.technical.revision_required is True
    assert package.technical.confidence < 0.5


# ===========================================================================
# 9. Tensions collected from all domain outputs
# ===========================================================================

@pytest.mark.asyncio
async def test_tensions_collected_from_all_agents():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL", tensions=["TECHNICAL>BUDGET"]))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE", tensions=["CREATIVE>BUDGET"]))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        package = await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    # 2 unique tensions across KAITO + HANA
    assert package.total_tensions == 2


# ===========================================================================
# 10. Resolutions passed to AIKO
# ===========================================================================

@pytest.mark.asyncio
async def test_resolutions_passed_to_aiko():
    org_id = uuid.uuid4()
    db = _make_db()
    received_resolutions = []

    async def capture_aiko(mandate, domain_outputs, risk_matrix, resolutions):
        received_resolutions.extend(resolutions)
        return _make_domain_output("COMMUNICATION")

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        # AKIRA flags HIGH margin risk → CREATIVE>BUDGET tension → resolution
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE", tensions=["CREATIVE>BUDGET"]))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output(
            "FINANCE", gates={"MARGIN_RISK_LEVEL": "HIGH"}
        ))
        m_ai.run = capture_aiko

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(),
            input=_make_input(budget=5000.0, duration_hours=8.0, budget_currency="USD"),
        )

    # CREATIVE>BUDGET with HIGH budget_pressure → resolution emitted
    assert len(received_resolutions) >= 1
    tension_types = [r.tension for r in received_resolutions]
    assert "CREATIVE>BUDGET" in tension_types


# ===========================================================================
# 11. Cross-org access rejected with 403
# ===========================================================================

def test_cross_org_rejected_403():
    from api.routes.shogun import generate_production
    from api.models.shogun_schemas import ProductionInput

    org_id = uuid.uuid4()
    different_org_id = uuid.uuid4()

    ctx = _make_ctx(org_id=different_org_id)  # ctx.org_id != org_id
    db = _make_db()

    import pytest as _pytest
    with _pytest.raises(HTTPException) as exc_info:
        # Call sync wrapper — FastAPI dependency injection not used in unit test
        import asyncio
        asyncio.get_event_loop().run_until_complete(
            generate_production(
                org_id=org_id,
                body=_make_input(),
                db=db,
                ctx=ctx,
            )
        )

    assert exc_info.value.status_code == 403


# ===========================================================================
# 12. total_tensions equals unique tension count across all agents
# ===========================================================================

@pytest.mark.asyncio
async def test_total_tensions_equals_unique_tension_count():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        # Same tension emitted twice by two agents — should count as 1
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL", tensions=["TECHNICAL>BUDGET"]))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE", tensions=["TECHNICAL>BUDGET", "CREATIVE>BUDGET"]))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        package = await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    # TECHNICAL>BUDGET (deduplicated) + CREATIVE>BUDGET = 2 unique tensions
    assert package.total_tensions == 2


# ===========================================================================
# 13. Each agent called exactly once (no recursion)
# ===========================================================================

@pytest.mark.asyncio
async def test_each_agent_called_exactly_once():
    org_id = uuid.uuid4()
    db = _make_db()

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        await shogun_orchestrator.generate_production_package(
            db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
        )

    m_k.run.assert_called_once()
    m_h.run.assert_called_once()
    m_r.run.assert_called_once()
    m_a.run.assert_called_once()
    m_ai.run.assert_called_once()


# ===========================================================================
# 14. DB persistence failure propagates — no partial writes
# ===========================================================================

@pytest.mark.asyncio
async def test_db_commit_failure_propagates_cleanly():
    """If db.commit() raises, the exception propagates — no silent swallow."""
    org_id = uuid.uuid4()
    db = _make_db()
    db.commit.side_effect = RuntimeError("DB connection lost")

    with (
        patch("backend.services.shogun_orchestrator._kaito") as m_k,
        patch("backend.services.shogun_orchestrator._hana") as m_h,
        patch("backend.services.shogun_orchestrator._ryu") as m_r,
        patch("backend.services.shogun_orchestrator._akira") as m_a,
        patch("backend.services.shogun_orchestrator._aiko") as m_ai,
        patch("backend.services.shogun_orchestrator.log_event"),
    ):
        m_k.run = AsyncMock(return_value=_make_domain_output("TECHNICAL"))
        m_h.run = AsyncMock(return_value=_make_domain_output("CREATIVE"))
        m_r.run = AsyncMock(return_value=_make_domain_output("LOGISTICS"))
        m_a.run = AsyncMock(return_value=_make_domain_output("FINANCE"))
        m_ai.run = AsyncMock(return_value=_make_domain_output("COMMUNICATION"))

        with pytest.raises(RuntimeError, match="DB connection lost"):
            await shogun_orchestrator.generate_production_package(
                db, org_id=org_id, actor_id=uuid.uuid4(), input=_make_input()
            )

    # db.add was called (record staged) but commit raised — no commit occurred
    db.add.assert_called_once()
    db.commit.assert_called_once()

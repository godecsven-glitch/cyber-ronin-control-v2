"""Tests for Phase 24 — SHOGUN Tension Resolver.

Coverage (10 tests):
  1.  CREATIVE>BUDGET + HIGH pressure → DOWNGRADE_CREATIVE_SCOPE / WARNING
  2.  CREATIVE>BUDGET + LOW pressure → ALLOW / INFO
  3.  TECHNICAL>BUDGET + HIGH pressure → DOWNGRADE_TECHNICAL_SPEC / WARNING
  4.  TECHNICAL>BUDGET + MEGA complexity → ALLOW_OVERRIDE / WARNING
  5.  BUDGET>CLIENT + any pressure → ESCALATE_TO_CLIENT / WARNING
  6.  LOGISTICS>CLIENT + any pressure → FLAG_DELIVERY_RISK / INFO
  7.  No tensions → empty list
  8.  Multiple tensions → all resolved independently
  9.  Unknown tension string → silently ignored (no crash)
  10. Duplicate tensions → resolved exactly once

All tests are pure Python — no mocks, no DB.
"""

from api.models.shogun_schemas import ProductionClassification
from backend.services.shogun_tension_resolver import resolve


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _cls(complexity="MEDIUM", budget_pressure="MEDIUM"):
    return ProductionClassification(
        complexity=complexity,
        archetype="RUN_AND_GUN",
        budget_pressure=budget_pressure,
    )


# ===========================================================================
# 1. CREATIVE>BUDGET + HIGH pressure → DOWNGRADE_CREATIVE_SCOPE / WARNING
# ===========================================================================

def test_creative_over_budget_high_pressure_downgrades_scope():
    resolutions = resolve(["CREATIVE>BUDGET"], _cls(budget_pressure="HIGH"))
    assert len(resolutions) == 1
    r = resolutions[0]
    assert r.tension == "CREATIVE>BUDGET"
    assert r.action == "DOWNGRADE_CREATIVE_SCOPE"
    assert r.severity == "WARNING"


# ===========================================================================
# 2. CREATIVE>BUDGET + LOW pressure → ALLOW / INFO
# ===========================================================================

def test_creative_over_budget_low_pressure_allows():
    resolutions = resolve(["CREATIVE>BUDGET"], _cls(budget_pressure="LOW"))
    assert len(resolutions) == 1
    assert resolutions[0].action == "ALLOW"
    assert resolutions[0].severity == "INFO"


# ===========================================================================
# 3. TECHNICAL>BUDGET + HIGH pressure → DOWNGRADE_TECHNICAL_SPEC / WARNING
# ===========================================================================

def test_technical_over_budget_high_pressure_downgrades():
    resolutions = resolve(["TECHNICAL>BUDGET"], _cls(budget_pressure="HIGH"))
    assert len(resolutions) == 1
    r = resolutions[0]
    assert r.action == "DOWNGRADE_TECHNICAL_SPEC"
    assert r.severity == "WARNING"


# ===========================================================================
# 4. TECHNICAL>BUDGET + MEGA complexity → ALLOW_OVERRIDE / WARNING
# ===========================================================================

def test_technical_over_budget_mega_complexity_allows_override():
    resolutions = resolve(
        ["TECHNICAL>BUDGET"],
        _cls(complexity="MEGA", budget_pressure="HIGH"),
    )
    assert len(resolutions) == 1
    r = resolutions[0]
    assert r.action == "ALLOW_OVERRIDE"
    assert r.severity == "WARNING"


# ===========================================================================
# 5. BUDGET>CLIENT + any pressure → ESCALATE_TO_CLIENT / WARNING
# ===========================================================================

def test_budget_over_client_always_escalates_regardless_of_pressure():
    for pressure in ("LOW", "MEDIUM", "HIGH"):
        resolutions = resolve(["BUDGET>CLIENT"], _cls(budget_pressure=pressure))
        assert len(resolutions) == 1
        assert resolutions[0].action == "ESCALATE_TO_CLIENT"
        assert resolutions[0].severity == "WARNING"


# ===========================================================================
# 6. LOGISTICS>CLIENT → FLAG_DELIVERY_RISK / INFO
# ===========================================================================

def test_logistics_over_client_flags_delivery_risk():
    resolutions = resolve(["LOGISTICS>CLIENT"], _cls())
    assert len(resolutions) == 1
    assert resolutions[0].action == "FLAG_DELIVERY_RISK"
    assert resolutions[0].severity == "INFO"


# ===========================================================================
# 7. No tensions → empty list
# ===========================================================================

def test_no_tensions_returns_empty_list():
    resolutions = resolve([], _cls())
    assert resolutions == []


# ===========================================================================
# 8. Multiple tensions → all resolved independently
# ===========================================================================

def test_multiple_tensions_all_resolved():
    tensions = ["CREATIVE>BUDGET", "TECHNICAL>BUDGET", "LOGISTICS>CLIENT"]
    resolutions = resolve(tensions, _cls(budget_pressure="HIGH"))
    assert len(resolutions) == 3
    actions = {r.tension: r.action for r in resolutions}
    assert actions["CREATIVE>BUDGET"] == "DOWNGRADE_CREATIVE_SCOPE"
    assert actions["TECHNICAL>BUDGET"] == "DOWNGRADE_TECHNICAL_SPEC"
    assert actions["LOGISTICS>CLIENT"] == "FLAG_DELIVERY_RISK"


# ===========================================================================
# 9. Unknown tension string → silently ignored (no crash)
# ===========================================================================

def test_unknown_tension_string_ignored_safely():
    resolutions = resolve(["TOTALLY>UNKNOWN", "CREATIVE>BUDGET"], _cls(budget_pressure="LOW"))
    # Only the known tension is resolved; unknown one is dropped
    assert len(resolutions) == 1
    assert resolutions[0].tension == "CREATIVE>BUDGET"


# ===========================================================================
# 10. Duplicate tensions → resolved exactly once
# ===========================================================================

def test_duplicate_tensions_resolved_once():
    tensions = ["CREATIVE>BUDGET", "CREATIVE>BUDGET", "CREATIVE>BUDGET"]
    resolutions = resolve(tensions, _cls(budget_pressure="HIGH"))
    assert len(resolutions) == 1
    assert resolutions[0].tension == "CREATIVE>BUDGET"

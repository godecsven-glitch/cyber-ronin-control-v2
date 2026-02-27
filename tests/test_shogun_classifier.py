"""Tests for Phase 24 — SHOGUN Classifier.

Coverage (10 tests):
  1.  SOCIAL_MEDIA + MINIMAL → SIMPLE / SOCIAL
  2.  LIVE_EVENT + MEGA → MEGA / BROADCAST
  3.  DOCUMENTARY + STANDARD → MEDIUM / RUN_AND_GUN
  4.  FILM_TV + LARGE → COMPLEX / NARRATIVE
  5.  CORPORATE + STANDARD → MEDIUM / CORPORATE
  6.  Budget pressure LOW when well-funded (USD $10k/hr)
  7.  Budget pressure HIGH when underfunded (USD $500/hr)
  8.  Budget pressure MEDIUM in mid-range (USD $3k/hr)
  9.  Currency-aware: AUD thresholds differ from USD
  10. All 7 production_type values map to a valid archetype

All tests are pure Python — no mocks, no DB.
"""

import pytest

from api.models.shogun_schemas import ProductionInput
from backend.services.shogun_classifier import classify


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _input(**kwargs):
    defaults = dict(
        project_name="Test Project",
        production_type="DOCUMENTARY",
        scale="STANDARD",
        location="Sydney, Australia",
        duration_hours=8.0,
        budget=20000.0,
        budget_currency="USD",
    )
    defaults.update(kwargs)
    return ProductionInput(**defaults)


# ===========================================================================
# 1. SOCIAL_MEDIA + MINIMAL → SIMPLE / SOCIAL
# ===========================================================================

def test_social_media_minimal_maps_to_simple_social():
    result = classify(_input(production_type="SOCIAL_MEDIA", scale="MINIMAL"))
    assert result.complexity == "SIMPLE"
    assert result.archetype == "SOCIAL"


# ===========================================================================
# 2. LIVE_EVENT + MEGA → MEGA / BROADCAST
# ===========================================================================

def test_live_event_mega_maps_to_broadcast_mega():
    result = classify(_input(production_type="LIVE_EVENT", scale="MEGA"))
    assert result.complexity == "MEGA"
    assert result.archetype == "BROADCAST"


# ===========================================================================
# 3. DOCUMENTARY + STANDARD → MEDIUM / RUN_AND_GUN
# ===========================================================================

def test_documentary_standard_maps_to_run_and_gun_medium():
    result = classify(_input(production_type="DOCUMENTARY", scale="STANDARD"))
    assert result.complexity == "MEDIUM"
    assert result.archetype == "RUN_AND_GUN"


# ===========================================================================
# 4. FILM_TV + LARGE → COMPLEX / NARRATIVE
# ===========================================================================

def test_film_tv_large_maps_to_narrative_complex():
    result = classify(_input(production_type="FILM_TV", scale="LARGE"))
    assert result.complexity == "COMPLEX"
    assert result.archetype == "NARRATIVE"


# ===========================================================================
# 5. CORPORATE + STANDARD → MEDIUM / CORPORATE
# ===========================================================================

def test_corporate_standard_maps_to_corporate_medium():
    result = classify(_input(production_type="CORPORATE", scale="STANDARD"))
    assert result.complexity == "MEDIUM"
    assert result.archetype == "CORPORATE"


# ===========================================================================
# 6. Budget pressure LOW when well-funded (USD $10k/hour)
# ===========================================================================

def test_budget_pressure_low_when_well_funded():
    # $80k over 8 hours = $10k/hr → above LOW threshold ($5k/hr)
    result = classify(_input(budget=80000.0, duration_hours=8.0, budget_currency="USD"))
    assert result.budget_pressure == "LOW"


# ===========================================================================
# 7. Budget pressure HIGH when underfunded (USD $500/hr)
# ===========================================================================

def test_budget_pressure_high_when_underfunded():
    # $4k over 8 hours = $500/hr → below MEDIUM threshold ($2k/hr)
    result = classify(_input(budget=4000.0, duration_hours=8.0, budget_currency="USD"))
    assert result.budget_pressure == "HIGH"


# ===========================================================================
# 8. Budget pressure MEDIUM in mid-range (USD $3k/hr)
# ===========================================================================

def test_budget_pressure_medium_in_mid_range():
    # $24k over 8 hours = $3k/hr → between MEDIUM ($2k) and LOW ($5k)
    result = classify(_input(budget=24000.0, duration_hours=8.0, budget_currency="USD"))
    assert result.budget_pressure == "MEDIUM"


# ===========================================================================
# 9. Currency-aware: AUD thresholds differ from USD
# ===========================================================================

def test_budget_pressure_currency_aware_aud():
    # AUD LOW threshold is $7k/hr; $24k / 8h = $3k/hr → MEDIUM (not LOW)
    # Same numbers in USD would be MEDIUM too — test with near-threshold value
    # AUD MEDIUM threshold is $3k/hr; $25k / 8h = $3125/hr → MEDIUM
    # USD LOW threshold is $5k/hr; same $25k / 8h = $3125/hr → MEDIUM
    # Use $50k / 8h = $6.25k/hr → LOW in USD but MEDIUM in AUD (AUD LOW = $7k)
    usd_result = classify(_input(budget=50000.0, duration_hours=8.0, budget_currency="USD"))
    aud_result = classify(_input(budget=50000.0, duration_hours=8.0, budget_currency="AUD"))
    assert usd_result.budget_pressure == "LOW"   # $6.25k/hr >= $5k USD LOW threshold
    assert aud_result.budget_pressure == "MEDIUM" # $6.25k/hr < $7k AUD LOW threshold


# ===========================================================================
# 10. All 7 production types map to a valid archetype
# ===========================================================================

def test_all_production_types_have_archetype():
    valid_archetypes = {"RUN_AND_GUN", "BROADCAST", "COMMERCIAL", "SOCIAL", "CORPORATE", "NARRATIVE"}
    production_types = [
        "DOCUMENTARY", "COMMERCIAL", "LIVE_EVENT", "MUSIC_VIDEO",
        "FILM_TV", "CORPORATE", "SOCIAL_MEDIA",
    ]
    for pt in production_types:
        result = classify(_input(production_type=pt))
        assert result.archetype in valid_archetypes, (
            f"production_type={pt!r} mapped to unknown archetype {result.archetype!r}"
        )

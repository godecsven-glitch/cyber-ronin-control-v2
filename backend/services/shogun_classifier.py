"""SHOGUN Phase A — Production Classifier.

Pure Python. Zero LLM calls. Deterministic mapping from ProductionInput
to ProductionClassification.

Rules:
  complexity   → from scale (MINIMAL→SIMPLE, STANDARD→MEDIUM, LARGE→COMPLEX, MEGA→MEGA)
  archetype    → from production_type (7 types → 6 archetypes)
  budget_pressure → budget_per_hour vs per-currency thresholds
"""

from api.models.shogun_schemas import ProductionClassification, ProductionInput

# ---------------------------------------------------------------------------
# Mapping tables
# ---------------------------------------------------------------------------

_SCALE_TO_COMPLEXITY = {
    "MINIMAL": "SIMPLE",
    "STANDARD": "MEDIUM",
    "LARGE": "COMPLEX",
    "MEGA": "MEGA",
}

_TYPE_TO_ARCHETYPE = {
    "DOCUMENTARY": "RUN_AND_GUN",
    "COMMERCIAL": "COMMERCIAL",
    "LIVE_EVENT": "BROADCAST",
    "MUSIC_VIDEO": "COMMERCIAL",
    "FILM_TV": "NARRATIVE",
    "CORPORATE": "CORPORATE",
    "SOCIAL_MEDIA": "SOCIAL",
}

# budget_per_hour thresholds → budget_pressure
# If budget/duration_hours >= LOW threshold → LOW pressure (well-funded)
# If budget/duration_hours >= MEDIUM threshold → MEDIUM pressure
# Else → HIGH pressure (underfunded)
_BUDGET_THRESHOLDS = {
    "USD": {"LOW": 5000.0, "MEDIUM": 2000.0},
    "AUD": {"LOW": 7000.0, "MEDIUM": 3000.0},
    "EUR": {"LOW": 5000.0, "MEDIUM": 2000.0},
    "GBP": {"LOW": 4000.0, "MEDIUM": 1500.0},
}

# Default thresholds for currencies not explicitly listed
_DEFAULT_THRESHOLDS = {"LOW": 5000.0, "MEDIUM": 2000.0}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def classify(input: ProductionInput) -> ProductionClassification:
    """Classify a ProductionInput into complexity, archetype, budget_pressure.

    Purely deterministic. No LLM calls. No side effects.

    Args:
        input: User-supplied production brief.

    Returns:
        ProductionClassification with complexity, archetype, budget_pressure.
    """
    complexity = _SCALE_TO_COMPLEXITY[input.scale]
    archetype = _TYPE_TO_ARCHETYPE[input.production_type]
    budget_pressure = _classify_budget_pressure(input)

    return ProductionClassification(
        complexity=complexity,
        archetype=archetype,
        budget_pressure=budget_pressure,
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _classify_budget_pressure(input: ProductionInput) -> str:
    """Derive budget pressure from budget per hour vs currency thresholds."""
    thresholds = _BUDGET_THRESHOLDS.get(input.budget_currency, _DEFAULT_THRESHOLDS)
    budget_per_hour = input.budget / max(input.duration_hours, 0.1)

    if budget_per_hour >= thresholds["LOW"]:
        return "LOW"
    if budget_per_hour >= thresholds["MEDIUM"]:
        return "MEDIUM"
    return "HIGH"

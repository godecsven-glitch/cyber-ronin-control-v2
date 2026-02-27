"""Production Readiness Score — Constants and Weights.

All scoring thresholds and weights are defined here.
No magic numbers in services. No deviation from these values.
"""

# ============================================================================
# READINESS THRESHOLD
# ============================================================================

READINESS_THRESHOLD = 70  # Minimum score to consider a call sheet "ready"

# ============================================================================
# DOMAIN WEIGHTS (must sum to 1.0)
# ============================================================================

WEIGHTS: dict[str, float] = {
    "crew":      0.20,
    "contract":  0.20,
    "location":  0.15,
    "equipment": 0.15,
    "budget":    0.15,
    "risk":      0.15,
}

assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9, "WEIGHTS must sum to 1.0"

# ============================================================================
# CREW SCORING
# ============================================================================

CREW_ROLE_WEIGHT = 0.6        # % roles filled contributes 60% of crew score
CREW_DEPT_HEAD_WEIGHT = 0.4   # % dept heads assigned contributes 40% of crew score

# ============================================================================
# LOCATION SCORING
# ============================================================================

LOCATION_PERMIT_POINTS = 40       # Points for permit_status == "approved"
LOCATION_INSURANCE_POINTS = 30    # Points for insurance_verified == True
LOCATION_COMPLIANCE_POINTS = 30   # Points for compliance_status == "compliant"

# Hard caps (max score if condition fails)
LOCATION_NO_PERMIT_CAP = 50       # If permit not approved, cap score at 50
LOCATION_NO_INSURANCE_CAP = 40    # If insurance not verified, cap score at 40

# ============================================================================
# EQUIPMENT SCORING
# ============================================================================

EQUIPMENT_CONFLICT_PENALTY = 40   # Deducted if any equipment has conflict_flag == True

# ============================================================================
# BUDGET SCORING (tiered by variance %)
# ============================================================================

BUDGET_TIERS: list[tuple[float, int]] = [
    (5.0,  100),   # variance <= 5%  → 100
    (10.0, 80),    # variance <= 10% → 80
    (20.0, 60),    # variance <= 20% → 60
]
BUDGET_FLOOR_SCORE = 40           # variance > 20% → 40

# ============================================================================
# RISK SCORING (penalty per open risk by severity)
# ============================================================================

RISK_PENALTY: dict[str, int] = {
    "high":   20,
    "medium": 10,
    "low":    5,
}

# ============================================================================
# INTEGRITY DRIFT DETECTION (Phase 19)
# ============================================================================

DRIFT_WARNING_THRESHOLD = 5    # abs(new_score - prev_score) >= 5  → warning event
DRIFT_CRITICAL_THRESHOLD = 15  # abs(new_score - prev_score) >= 15 → critical event

# ============================================================================
# DOCUMENT SYSTEM — FIELD CLASSIFICATION (Phase 20)
# ============================================================================

# Field type identifiers
FIELD_TYPE_SYSTEM_LOCKED = "SYSTEM_LOCKED"
FIELD_TYPE_DATA_BOUND = "DATA_BOUND"
FIELD_TYPE_STRUCTURED_EDITABLE = "STRUCTURED_EDITABLE_BLOCK"
FIELD_TYPE_AI_SUGGESTED = "AI_SUGGESTED_BLOCK"

# System-locked fields: computed, never editable
SYSTEM_LOCKED_FIELDS: frozenset[str] = frozenset({
    "readiness_score",
    "budget_variance_pct",
    "risk_severity_index",
    "version",
    "minor_version",
    "generated_at",
    "published_at",
})

# Data-bound fields: editable only via domain model, never via document direct edit
DATA_BOUND_FIELDS: frozenset[str] = frozenset({
    "crew_names",
    "call_times",
    "location_address",
    "equipment_assignments",
    "production_id",
    "shooting_day_id",
})

# Structured editable blocks: limited rich text, character-capped, audited
STRUCTURED_EDITABLE_FIELDS: frozenset[str] = frozenset({
    "call_sheet_notes",
    "special_instructions",
    "safety_reminders",
    "additional_comments",
    "crew_list_notes",
    "equipment_notes",
    "budget_notes",
    "risk_mitigation_notes",
    "notice_body",
    "operational_notes",
})

# AI-suggested blocks: require explicit approval before display
AI_SUGGESTED_FIELDS: frozenset[str] = frozenset({
    "risk_summary",
    "weather_advisory",
    "safety_narrative",
})

# Full classification map (field_id → field type)
FIELD_CLASSIFICATIONS: dict[str, str] = {
    **{f: FIELD_TYPE_SYSTEM_LOCKED for f in SYSTEM_LOCKED_FIELDS},
    **{f: FIELD_TYPE_DATA_BOUND for f in DATA_BOUND_FIELDS},
    **{f: FIELD_TYPE_STRUCTURED_EDITABLE for f in STRUCTURED_EDITABLE_FIELDS},
    **{f: FIELD_TYPE_AI_SUGGESTED for f in AI_SUGGESTED_FIELDS},
}

# Editable block constraints
EDITABLE_BLOCK_MAX_CHARS: int = 2000       # Default character limit per block
EDITABLE_BLOCK_MAX_CHARS_NOTICE: int = 5000  # Extended limit for notice_body

# Override detection
OVERRIDE_READINESS_PENALTY: float = 20.0   # Score deduction when override_flag is True

# ============================================================================
# USER EXTENSIBILITY — COMPLIANCE SCORING (Phase 21)
# ============================================================================

# Penalties applied WITHIN domain scores (equipment_score, contract_score)
COMPLIANCE_EQUIPMENT_DOC_PENALTY: float = 15.0  # Per equipment item missing required docs
COMPLIANCE_CREW_DOC_PENALTY: float = 10.0       # Per crew member missing required certs
COMPLIANCE_EXPIRED_MULTIPLIER: float = 0.5      # Expired doc = 50% of full missing penalty

# Caps prevent single compliance gap from collapsing an entire domain score
MAX_EQUIPMENT_COMPLIANCE_PENALTY: float = 30.0
MAX_CREW_COMPLIANCE_PENALTY: float = 30.0

# Production-level required docs penalty (applied post-weighting, like override)
COMPLIANCE_USER_DOC_PENALTY: float = 10.0       # Per unverified/expired required doc
MAX_USER_DOC_COMPLIANCE_PENALTY: float = 30.0   # Total cap across all production docs

# File upload constraints
FILE_SIZE_LIMIT_BYTES: int = 50 * 1024 * 1024  # 50 MB
ALLOWED_MIME_TYPES: frozenset[str] = frozenset({
    "application/pdf",
    "image/jpeg",
    "image/png",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
})

# Structured storage path — all user documents stored under this root
STORAGE_BASE_PATH: str = "storage/productions"

# ============================================================================
# TIER SYSTEM — COMMERCIAL ENFORCEMENT (Phase 22)
# ============================================================================

TIER_FREE = "free"
TIER_PRO = "pro"
TIER_ENTERPRISE = "enterprise"

# Monthly publish caps per tier (per organization)
TIER_MONTHLY_PUBLISH_CAPS: dict[str, int] = {
    TIER_FREE:       50,
    TIER_PRO:        500,
    TIER_ENTERPRISE: 999_999,
}

# Per-minute request rate limits per tier
TIER_RATE_LIMITS_PER_MINUTE: dict[str, int] = {
    TIER_FREE:       20,
    TIER_PRO:        60,
    TIER_ENTERPRISE: 120,
}

# URL path suffixes/fragments that require PRO or above.
# FREE tier: call sheets (/call-sheets/*) only — readiness scoring + publish.
# Checked via substring match against request.url.path.
TIER_PRO_REQUIRED_PATH_FRAGMENTS: tuple[str, ...] = (
    "/integrity",      # Integrity Monitor endpoints
    "/user-documents", # User document uploads
    "/documents",      # Document registry (templates, PDF export)
    "/org-readiness",  # Portfolio analytics
)

# ============================================================================
# ORG READINESS — PORTFOLIO INDEX THRESHOLDS (Phase 23)
# ============================================================================

ORG_READINESS_GREEN = 80      # score >= 80 → green band
ORG_READINESS_YELLOW_MIN = 65  # 65 <= score < 80 → yellow band
ORG_READINESS_RED_MAX = 65    # score < 65 → red band (alert triggered)

ORG_READINESS_CALCULATION_VERSION = "1.0"  # Bump when formula changes

ALERT_ESCALATION_HOURS = 24  # Unacked alert older than this → escalation created

# Org readiness snapshot state thresholds (Phase 23B)
# These govern the state field on OrgReadinessSnapshot — separate from the
# alert-trigger thresholds above which govern Phase 23C alert creation.
ORG_READINESS_STATE_GREEN = 75   # score >= 75 → GREEN
ORG_READINESS_STATE_YELLOW = 50  # score >= 50 → YELLOW (else RED)

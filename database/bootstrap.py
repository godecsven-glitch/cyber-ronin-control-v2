"""Database bootstrap — idempotent schema initialization.

Behavior by environment:

  APP_ENV=development (default):
    1. Create all PostgreSQL ENUM types (PL/pgSQL exception-safe — works on all PG versions)
    2. Create all tables via Base.metadata.create_all (checkfirst=True — safe to re-run)
    3. Skips Alembic entirely

  APP_ENV=production:
    1. Create all PostgreSQL ENUM types (same idempotent DDL)
    2. Run Alembic migrations programmatically (database/migrate.py)
    3. Never calls create_all — Alembic owns the production schema

Rules:
  - Every ENUM in database/models.py must appear in _ALL_ENUMS below.
  - All models use PgENUM(..., create_type=False) — SQLAlchemy never auto-creates types.
  - This module is the single source of truth for ENUM DDL.
  - Adding a new ENUM to models.py requires a matching entry here.

ENUM creation strategy:
  CREATE TYPE IF NOT EXISTS is NOT supported for ENUM types on all PostgreSQL
  versions. We use the PL/pgSQL EXCEPTION pattern instead — universally supported:

    DO $$ BEGIN
        CREATE TYPE name AS ENUM (...);
    EXCEPTION WHEN duplicate_object THEN null;
    END $$;
"""

import logging
import os

from sqlalchemy import inspect, text

import database.models  # noqa: F401 — registers all ORM classes with Base
from database.base import Base, _get_engine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Canonical ENUM registry
#
# MUST match every PgENUM(...) declaration in database/models.py exactly.
# Order: alphabetical by type name.
# ---------------------------------------------------------------------------

_ALL_ENUMS: list[tuple[str, list[str]]] = [
    ("ai_suggestion_status",        ["pending", "approved", "rejected"]),
    ("budget_category",             ["above_the_line", "below_the_line", "post_production",
                                     "equipment", "locations", "travel_living",
                                     "insurance_legal", "other"]),
    ("compliance_status",           ["compliant", "non_compliant", "pending"]),
    ("contract_status",             ["offered", "pending", "signed", "declined", "completed"]),
    ("contract_type",               ["deal_memo", "buyout", "weekly", "daily", "flat_fee"]),
    ("crew_department",             ["directing", "producing", "camera", "sound", "lighting",
                                     "grip", "electric", "art", "wardrobe", "makeup", "post", "other"]),
    ("deliverable_platform",        ["broadcast", "cinema", "streaming", "social",
                                     "web", "archive", "internal"]),
    ("deliverable_status",          ["pending", "in_progress", "submitted", "approved", "rejected"]),
    ("document_category",           [
        "PERMIT", "INSURANCE", "CONTRACT", "CERTIFICATION",
        "TECHNICAL_SPEC", "SAFETY_DOCUMENT", "CUSTOM",
    ]),
    ("equipment_compliance_status", ["compliant", "non_compliant", "pending"]),
    ("equipment_owner",             ["internal", "external", "vendor"]),
    ("milestone_status",            ["not_started", "in_progress", "complete", "blocked", "skipped"]),
    ("org_member_role",             ["owner", "member", "project_lead", "org_admin", "executive"]),
    ("org_readiness_state",         ["GREEN", "YELLOW", "RED"]),
    ("org_status",                  ["active", "suspended"]),
    ("org_tier",                    ["free", "pro", "enterprise"]),
    ("permit_status",               ["pending", "approved", "denied"]),
    ("phase_name",                  ["development", "pre_production", "production",
                                     "post_production", "delivery", "archive", "finance", "legal"]),
    ("phase_status",                ["not_required", "planned", "active", "complete", "skipped"]),
    ("project_scale",               ["micro", "standard", "large", "enterprise"]),
    ("project_status",              ["planning", "active", "on_hold", "closed", "archived"]),
    ("project_type",                ["commercial", "documentary", "social_content", "branded_content",
                                     "event_coverage", "internal_corporate", "digital_only", "multi_platform"]),
    ("risk_severity",               ["low", "medium", "high"]),
    ("risk_status",                 ["open", "resolved"]),
    ("scene_day_night",             ["D", "N", "D/N", "N/D"]),
    ("scene_int_ext",               ["INT", "EXT", "INT/EXT", "EXT/INT"]),
    ("severity_level",              ["warning", "critical"]),
    ("verification_status",         ["pending", "verified", "rejected"]),
]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _ensure_enums(conn) -> None:
    """Create all ENUM types that do not yet exist. Safe to call multiple times.

    Uses the PL/pgSQL EXCEPTION pattern — supported on all PostgreSQL versions.
    CREATE TYPE IF NOT EXISTS is NOT reliable for ENUM types across PG versions.
    """
    for type_name, values in _ALL_ENUMS:
        quoted_values = ", ".join(f"'{v}'" for v in values)
        # PL/pgSQL block: attempt CREATE, silently skip if already exists
        sql = f"""
DO $$
BEGIN
    CREATE TYPE {type_name} AS ENUM ({quoted_values});
EXCEPTION WHEN duplicate_object THEN null;
END $$;
"""
        conn.execute(text(sql))
        logger.debug("ENUM ensured: %s", type_name)
    logger.info("All %d ENUM types verified", len(_ALL_ENUMS))


def _schema_exists(engine) -> bool:
    """Return True if the core schema is already present.

    Uses the 'organizations' table as the sentinel — it is created early in
    migration 005 and its presence means Alembic (or a previous bootstrap)
    has already set up the full schema.
    """
    inspector = inspect(engine)
    return "organizations" in inspector.get_table_names()


def _ensure_tables(engine) -> None:
    """Create all tables that do not yet exist.

    If the schema sentinel ('organizations' table) already exists, skip
    create_all entirely — the schema was set up by Alembic or a prior boot.
    This prevents duplicate-index errors when running against an existing DB.
    """
    if _schema_exists(engine):
        logger.info("Schema already present — skipping create_all (existing DB detected)")
        return
    Base.metadata.create_all(bind=engine, checkfirst=True)
    logger.info("Schema tables created via create_all")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def ensure_database_ready() -> None:
    """Idempotent bootstrap entry point. Called from api/lifecycle.py on startup.

    Never raises in development — logs the error and returns so the server
    can still start (useful when DB is temporarily unavailable).

    Raises in production — a broken schema is a fatal startup condition.
    """
    app_env = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development")).lower()
    logger.info("Database bootstrap starting (APP_ENV=%s)", app_env)

    try:
        engine = _get_engine()
        
        # Check if using SQLite (no ENUM support)
        is_sqlite = "sqlite" in str(engine.url).lower()

        # Step 1 — Ensure all ENUM types exist (idempotent) - skip for SQLite
        if not is_sqlite:
            with engine.begin() as conn:
                _ensure_enums(conn)
        else:
            logger.info("Using SQLite - skipping PostgreSQL ENUM creation")

        # Step 2 — Create tables (dev) or run migrations (prod)
        if app_env == "production":
            from database.migrate import run_migrations
            run_migrations()
        else:
            _ensure_tables(engine)

        logger.info("Database bootstrap complete (APP_ENV=%s)", app_env)

    except Exception as exc:
        logger.error("Database bootstrap failed: %s", exc)
        if app_env == "production":
            raise
        # Development: log and continue — server still starts
        logger.warning(
            "Server starting despite DB bootstrap failure. "
            "Requests requiring DB will fail until the database is available."
        )

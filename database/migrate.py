"""Programmatic Alembic migration runner.

Used by database/bootstrap.py in production mode (APP_ENV=production).
Never called in development — bootstrap uses create_all() there instead.

The user must NEVER run `alembic upgrade head` manually.
All schema changes are applied automatically on server startup.
"""

import logging
import os

logger = logging.getLogger(__name__)


def run_migrations() -> None:
    """Run all pending Alembic migrations (upgrade to head).

    Raises on failure so that production startup fails fast with a clear log.
    """
    from alembic import command
    from alembic.config import Config

    # alembic.ini lives in the project root (parent of this file's package)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    alembic_ini = os.path.join(project_root, "alembic.ini")

    if not os.path.exists(alembic_ini):
        logger.error(
            "alembic.ini not found at %s — cannot run migrations. "
            "Ensure the file exists in the project root.",
            alembic_ini,
        )
        raise FileNotFoundError(f"alembic.ini not found: {alembic_ini}")

    logger.info("Running Alembic migrations (upgrade head) from %s", alembic_ini)
    cfg = Config(alembic_ini)
    command.upgrade(cfg, "head")
    logger.info("Alembic migrations applied successfully")

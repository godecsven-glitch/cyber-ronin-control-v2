"""GCP Secret Manager integration for production secret loading.

In production: fetches a single JSON secret from GCP Secret Manager and
populates os.environ with its values (memory only, never written to disk).

In development/staging: no-op — secrets are read from the existing environment
variables (loaded from .env files or shell).

Must be called BEFORE initialize_config() and BEFORE any database imports,
since DATABASE_URL and CYBER_RONIN_API_KEY may come from Secret Manager.

Secret payload format (JSON):
    {
        "CYBER_RONIN_API_KEY": "cr_live_...",
        "DATABASE_URL": "postgresql://...",
        "ANTHROPIC_API_KEY": "sk-ant-...",
        "FIRESTORE_PROJECT_ID": "..."
    }
"""

import json
import logging
import os
import sys

logger = logging.getLogger(__name__)

# Keys that are required when running in production
_REQUIRED_PRODUCTION_SECRETS = {
    "CYBER_RONIN_API_KEY",
    "DATABASE_URL",
}


def load_secrets() -> None:
    """Load secrets from GCP Secret Manager into os.environ (production only).

    In non-production environments this is a no-op.
    Fails fast (sys.exit(1)) if required secrets are missing in production.
    Never logs secret values.
    """
    environment = os.environ.get("ENVIRONMENT", "development").lower()

    if environment != "production":
        logger.debug(
            "Secrets: environment=%s — skipping Secret Manager (not production)",
            environment,
        )
        return

    gcp_project_id = os.environ.get("GCP_PROJECT_ID")
    secret_name = os.environ.get("SECRET_MANAGER_SECRET_NAME", "cyber-ronin-secrets")

    if not gcp_project_id:
        logger.critical(
            "GCP_PROJECT_ID is not set — cannot load secrets from Secret Manager"
        )
        sys.exit(1)

    secret_payload = _fetch_secret(gcp_project_id, secret_name)
    if secret_payload is None:
        sys.exit(1)

    # Write each key from the secret payload into os.environ (memory only)
    for key, value in secret_payload.items():
        if not isinstance(value, str):
            logger.warning("Secret key %s has non-string value — skipping", key)
            continue
        os.environ[key] = value

    logger.info(
        "Secrets loaded from Secret Manager",
        extra={"secret_name": secret_name, "keys_loaded": len(secret_payload)},
    )

    # Validate required secrets are present after loading
    missing = _REQUIRED_PRODUCTION_SECRETS - set(os.environ.keys())
    if missing:
        logger.critical(
            "Required secrets missing after Secret Manager load: %s",
            ", ".join(sorted(missing)),
        )
        sys.exit(1)


def _fetch_secret(project_id: str, secret_name: str) -> dict | None:
    """Fetch and parse a JSON secret from GCP Secret Manager.

    Returns the parsed dict on success, None on failure.
    Never raises — all exceptions are caught and logged.
    """
    try:
        from google.cloud import secretmanager  # type: ignore[import-untyped]
    except ImportError:
        logger.critical(
            "google-cloud-secret-manager is not installed. "
            "Run: pip install google-cloud-secret-manager"
        )
        return None

    try:
        client = secretmanager.SecretManagerServiceClient()
        resource_name = (
            f"projects/{project_id}/secrets/{secret_name}/versions/latest"
        )
        response = client.access_secret_version(name=resource_name)
        payload_bytes = response.payload.data

        try:
            payload = json.loads(payload_bytes.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            logger.critical("Failed to parse secret payload as JSON: %s", e)
            return None

        if not isinstance(payload, dict):
            logger.critical("Secret payload must be a JSON object (dict), got %s", type(payload))
            return None

        return payload

    except Exception as e:
        logger.critical(
            "Failed to fetch secret %s from GCP project %s: %s",
            secret_name, project_id, e,
        )
        return None

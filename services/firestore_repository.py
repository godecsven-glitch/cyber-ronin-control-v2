"""Firestore implementation of MissionRepository.

Production-grade persistence with:
- Proper error mapping
- Retry logic with backoff
- Cost-aware operations
- No Firestore types leak into domain
"""

import logging
from datetime import datetime, timezone
from typing import Any

from google.cloud import firestore
from google.api_core import retry as google_retry
from google.api_core.exceptions import (
    NotFound,
    PermissionDenied,
    ServiceUnavailable,
    DeadlineExceeded,
    GoogleAPICallError,
)

from core.config import get_config
from core.exceptions import AgentExecutionError
from services.mission_repository import MissionRepository

logger = logging.getLogger(__name__)

# Retry configuration for transient failures
RETRY_PREDICATE = google_retry.if_transient_error
RETRY_DEADLINE = 30.0  # seconds
MAX_RETRIES = 3


class FirestoreMissionRepository(MissionRepository):
    """
    Firestore-backed mission repository.

    Design principles:
    - All Firestore types contained within this module
    - Domain objects remain pure Python dicts
    - ISO 8601 strings for timestamps (not Firestore Timestamp)
    - Full document writes (avoid partial drift)
    - Retry only on transient errors
    """

    COLLECTION_NAME = "missions"

    def __init__(self, project_id: str | None = None):
        """
        Initialize Firestore repository.

        Args:
            project_id: GCP project ID (uses config if None)
        """
        if project_id is None:
            config = get_config()
            project_id = config.firestore_project_id

        if not project_id:
            raise ValueError("Firestore project ID is required")

        self.project_id = project_id
        self._db: firestore.Client | None = None
        self._collection: firestore.CollectionReference | None = None

    def _get_db(self) -> firestore.Client:
        """Get or create Firestore client (lazy initialization)."""
        if self._db is None:
            self._db = firestore.Client(project=self.project_id)
            self._collection = self._db.collection(self.COLLECTION_NAME)
        return self._db

    def _get_collection(self) -> firestore.CollectionReference:
        """Get missions collection reference."""
        if self._collection is None:
            self._get_db()
        return self._collection

    def _map_firestore_error(self, error: GoogleAPICallError, mission_id: str | None = None) -> AgentExecutionError:
        """
        Map Firestore exceptions to domain errors.

        Never bubble raw Google errors to domain.
        """
        error_type = type(error).__name__
        message = str(error)

        if isinstance(error, NotFound):
            return AgentExecutionError(
                f"Mission not found: {message}",
                mission_id=mission_id,
            )
        elif isinstance(error, PermissionDenied):
            return AgentExecutionError(
                f"Permission denied accessing Firestore: {message}",
                mission_id=mission_id,
            )
        elif isinstance(error, ServiceUnavailable):
            return AgentExecutionError(
                f"Firestore service unavailable: {message}",
                mission_id=mission_id,
            )
        elif isinstance(error, DeadlineExceeded):
            return AgentExecutionError(
                f"Firestore operation timeout: {message}",
                mission_id=mission_id,
            )
        else:
            return AgentExecutionError(
                f"Firestore database error ({error_type}): {message}",
                mission_id=mission_id,
            )

    def _create_retry_config(self) -> google_retry.Retry:
        """Create retry configuration for transient failures."""
        return google_retry.Retry(
            predicate=RETRY_PREDICATE,
            initial=1.0,  # Start with 1 second
            maximum=10.0,  # Max 10 seconds between retries
            multiplier=2.0,  # Exponential backoff
            deadline=RETRY_DEADLINE,
        )

    def _document_to_dict(
        self, doc: firestore.DocumentSnapshot
    ) -> dict[str, Any] | None:
        """
        Convert Firestore document to domain dict.

        Sanitizes Firestore types (Timestamp → ISO 8601 string).
        """
        if not doc.exists:
            return None

        data = doc.to_dict()

        # Convert Firestore Timestamp to ISO 8601 string
        for key in ["created_at", "updated_at"]:
            if key in data and hasattr(data[key], "isoformat"):
                data[key] = data[key].isoformat()

        return data

    def save_mission_request(
        self, mission_id: str, mission_payload: dict[str, Any]
    ) -> None:
        """
        Store mission request in Firestore.

        Uses .set() with merge=False for full document write.
        """
        try:
            collection = self._get_collection()
            doc_ref = collection.document(mission_id)

            document = {
                "mission_id": mission_id,
                "request": mission_payload,
                "status": "pending",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "metadata": {
                    "version": "1.0",
                    "repository": "firestore",
                },
            }

            retry_config = self._create_retry_config()
            doc_ref.set(document, retry=retry_config)

            logger.debug(
                f"Mission request saved: {mission_id}",
                extra={"mission_id": mission_id, "operation": "save_request"},
            )

        except GoogleAPICallError as e:
            domain_error = self._map_firestore_error(e, mission_id)
            logger.error(
                f"Failed to save mission request: {domain_error}",
                extra={"mission_id": mission_id, "error": str(e)},
            )
            raise domain_error

    def save_mission_result(
        self, mission_id: str, mission_report: dict[str, Any]
    ) -> None:
        """
        Store mission result in Firestore.

        Updates existing document with result and final status.
        """
        try:
            collection = self._get_collection()
            doc_ref = collection.document(mission_id)

            # Use update to preserve request data, only change result fields
            updates = {
                "result": mission_report,
                "status": mission_report.get("STATUS", "unknown").lower(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }

            retry_config = self._create_retry_config()
            doc_ref.update(updates, retry=retry_config)

            logger.debug(
                f"Mission result saved: {mission_id}",
                extra={
                    "mission_id": mission_id,
                    "operation": "save_result",
                    "status": updates["status"],
                },
            )

        except NotFound:
            # Document doesn't exist - create with full data
            document = {
                "mission_id": mission_id,
                "result": mission_report,
                "status": mission_report.get("STATUS", "unknown").lower(),
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "metadata": {
                    "version": "1.0",
                    "repository": "firestore",
                    "orphaned_result": True,
                },
            }
            doc_ref = self._get_collection().document(mission_id)
            doc_ref.set(document)

            logger.warning(
                f"Mission result saved without prior request: {mission_id}",
                extra={"mission_id": mission_id},
            )

        except GoogleAPICallError as e:
            domain_error = self._map_firestore_error(e, mission_id)
            logger.error(
                f"Failed to save mission result: {domain_error}",
                extra={"mission_id": mission_id, "error": str(e)},
            )
            raise domain_error

    def get_mission(self, mission_id: str) -> dict[str, Any] | None:
        """
        Retrieve mission from Firestore.

        Returns domain dict or None if not found.
        """
        try:
            collection = self._get_collection()
            doc_ref = collection.document(mission_id)

            retry_config = self._create_retry_config()
            doc = doc_ref.get(retry=retry_config)

            if not doc.exists:
                logger.debug(
                    f"Mission not found: {mission_id}",
                    extra={"mission_id": mission_id, "operation": "get"},
                )
                return None

            data = self._document_to_dict(doc)

            logger.debug(
                f"Mission retrieved: {mission_id}",
                extra={"mission_id": mission_id, "operation": "get"},
            )

            return data

        except GoogleAPICallError as e:
            domain_error = self._map_firestore_error(e, mission_id)
            logger.error(
                f"Failed to get mission: {domain_error}",
                extra={"mission_id": mission_id, "error": str(e)},
            )
            raise domain_error

    def check_health(self) -> tuple[bool, str]:
        """
        Check Firestore connectivity.

        Returns:
            Tuple of (healthy, message)
        """
        try:
            # Lightweight operation - get collection metadata
            collection = self._get_collection()
            # Try to get a document (limit 1) to verify connectivity
            list(collection.limit(1).stream())
            return True, "Firestore connection healthy"
        except Exception as e:
            logger.error(f"Firestore health check failed: {e}")
            return False, f"Firestore unavailable: {str(e)}"

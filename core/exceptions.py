"""Core exceptions for agent execution and commercial enforcement."""

from typing import Optional

from fastapi import HTTPException


class AgentExecutionError(Exception):
    """Raised when agent execution fails."""

    def __init__(
        self,
        message: str,
        agent_name: Optional[str] = None,
        mission_id: Optional[str] = None,
    ):
        self.message = message
        self.agent_name = agent_name
        self.mission_id = mission_id
        super().__init__(self.message)


class SchemaValidationError(Exception):
    """Raised when agent response does not conform to RESPONSE SCHEMA 1.0."""

    def __init__(
        self,
        message: str,
        missing_fields: Optional[list[str]] = None,
        malformed_fields: Optional[list[str]] = None,
        raw_response: Optional[str] = None,
    ):
        self.message = message
        self.missing_fields = missing_fields or []
        self.malformed_fields = malformed_fields or []
        self.raw_response = raw_response
        super().__init__(self.message)


class LLMTransportError(Exception):
    """Raised when LLM API communication fails."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        retry_count: int = 0,
    ):
        self.message = message
        self.status_code = status_code
        self.retry_count = retry_count
        super().__init__(self.message)


class ReadinessThresholdError(Exception):
    """Raised when a call sheet's readiness score is below the required threshold."""

    def __init__(self, score: float, threshold: float):
        self.score = score
        self.threshold = threshold
        super().__init__(
            f"Readiness score {score:.1f} is below threshold {threshold}. "
            f"Resolve blocking issues before publishing."
        )


class LockedFieldError(Exception):
    """Raised when attempting to edit a SYSTEM_LOCKED or DATA_BOUND field."""

    def __init__(self, field_id: str, field_type: str):
        self.field_id = field_id
        self.field_type = field_type
        super().__init__(
            f"Field '{field_id}' is {field_type} and cannot be directly edited. "
            f"SYSTEM_LOCKED fields are computed. DATA_BOUND fields must be modified "
            f"via the domain model (crew, equipment, location, etc.)."
        )


class AIApprovalRequiredError(Exception):
    """Raised when an AI-suggested block has not yet been approved."""

    def __init__(self, field_id: str, status: str):
        self.field_id = field_id
        self.status = status
        super().__init__(
            f"AI suggestion for field '{field_id}' has status '{status}'. "
            f"Must be approved before use. Approve, edit, or reject via the "
            f"suggestions endpoint."
        )


class DocumentOverrideError(Exception):
    """Raised when an override is detected that conflicts with source data."""

    def __init__(self, document_id: str, reason: str):
        self.document_id = document_id
        self.reason = reason
        super().__init__(
            f"Override detected for document '{document_id}': {reason}. "
            f"Document is marked as out-of-sync. Regenerate from source or resolve conflict."
        )


class EditableBlockTooLongError(Exception):
    """Raised when an editable block value exceeds the character limit."""

    def __init__(self, field_id: str, length: int, max_chars: int):
        self.field_id = field_id
        self.length = length
        self.max_chars = max_chars
        super().__init__(
            f"Field '{field_id}' value is {length} characters, "
            f"exceeding the limit of {max_chars}."
        )


class TierLimitError(HTTPException):
    """Raised when an organization has exceeded its monthly tier usage cap.

    Returns HTTP 402 Payment Required.
    FastAPI handles this directly — no custom exception handler needed.
    """

    def __init__(self, tier: str, resource_type: str, cap: int) -> None:
        self.tier = tier
        self.resource_type = resource_type
        self.cap = cap
        super().__init__(
            status_code=402,
            detail=(
                f"Monthly {resource_type} limit of {cap} reached for tier '{tier}'. "
                f"Upgrade to a higher tier to continue."
            ),
        )


class TierFeatureError(HTTPException):
    """Raised when an organization's tier does not permit access to a feature.

    Returns HTTP 403 Forbidden.
    FastAPI handles this directly — no custom exception handler needed.
    """

    def __init__(self, tier: str, feature: str) -> None:
        self.tier = tier
        self.feature = feature
        super().__init__(
            status_code=403,
            detail=(
                f"Feature '{feature}' is not available on tier '{tier}'. "
                f"Upgrade to PRO or ENTERPRISE to access this feature."
            ),
        )


class PlanLimitExceededError(HTTPException):
    """Raised when a Starter org tries to exceed the active project cap.

    Returns HTTP 402 Payment Required.
    """

    def __init__(self, cap: int) -> None:
        self.cap = cap
        super().__init__(
            status_code=402,
            detail=(
                f"Starter plan limit: maximum {cap} active projects. "
                f"Upgrade to Studio or Enterprise to create more projects."
            ),
        )


class TrialExpiredError(HTTPException):
    """Raised when an org's trial period has ended and no active plan is in place.

    Returns HTTP 402 Payment Required.
    """

    def __init__(self) -> None:
        super().__init__(
            status_code=402,
            detail=(
                "Your trial period has expired. "
                "Activate a plan to continue creating projects and call sheets."
            ),
        )


class GateViolationError(AgentExecutionError):
    """Raised when agent response violates domain-specific validation rules."""

    def __init__(
        self,
        agent_name: str,
        mission_id: str,
        violations: list[str],
        context: Optional[dict] = None,
    ):
        self.violations = violations
        self.context = context or {}

        message = (
            f"Gate validation failed for agent '{agent_name}' "
            f"in mission '{mission_id}'. "
            f"Violations: {', '.join(violations)}"
        )

        super().__init__(
            message=message,
            agent_name=agent_name,
            mission_id=mission_id,
        )

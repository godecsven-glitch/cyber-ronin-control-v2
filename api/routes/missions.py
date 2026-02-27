"""Mission orchestration API routes with production resilience."""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from api.middleware.auth import require_api_key
from api.middleware.rate_limit_redis import RateLimitConfig, require_rate_limit
from api.middleware.request_id import get_request_id
from api.middleware.timeout import MissionTimeoutError, execute_with_timeout
from api.models.schemas import MissionRequest, MissionResponse
from api.lifecycle import track_active_request
from core.config import get_config
from core.logging_config import get_correlation_id_logger, get_mission_logger
from core.orchestrator import ShogunOrchestrator
from services.mission_repository import MissionRepository
from services import InMemoryMissionRepository, FirestoreMissionRepository

router = APIRouter()
logger = logging.getLogger(__name__)

# Lazy-initialized repository (set on first access)
_repository: MissionRepository | None = None


def _get_repository() -> MissionRepository:
    """Get or initialize repository based on config."""
    global _repository
    if _repository is None:
        config = get_config()
        if config.repository_backend == "firestore":
            logger.info("Using Firestore repository backend")
            _repository = FirestoreMissionRepository()
        else:
            logger.info("Using in-memory repository backend")
            _repository = InMemoryMissionRepository()
    return _repository


def _get_rate_limit_config() -> RateLimitConfig:
    """Get rate limit config from app config."""
    config = get_config()
    return RateLimitConfig(
        requests_per_window=config.rate_limit_per_minute,
        window_seconds=60,
        daily_limit=config.daily_mission_limit,
    )


def get_mission_repository() -> MissionRepository:
    """Dependency provider for MissionRepository."""
    return _get_repository()


@router.post(
    "/",
    response_model=MissionResponse,
    status_code=status.HTTP_200_OK,
)
async def execute_mission(
    request: Request,
    response: Response,
    mission_request: MissionRequest,
    repository: MissionRepository = Depends(get_mission_repository),
    _auth: None = Depends(require_api_key),
) -> MissionResponse:
    """
    Execute a mission via SHOGUN orchestrator.

    **Authentication required**: X-API-Key header
    **Rate limited**: Configurable requests per minute per API key
    **Timeout**: Configurable execution timeout (default 30s)
    """
    async with track_active_request():
        request_id = get_request_id(request)
        log = get_correlation_id_logger(logger, request_id)
        log = get_mission_logger(log, mission_request.mission_id)

        # Phase 4.3: Rate Limiting
        rate_headers = require_rate_limit(request, _get_rate_limit_config())
        for header_name, header_value in rate_headers.items():
            response.headers[header_name] = str(header_value)

        log.info("Mission execution started")

        try:
            # Execute with timeout guard
            return await execute_with_timeout(
                _execute_mission_internal,
                mission_request,
                repository,
                log,
            )

        except MissionTimeoutError:
            log.error("Mission execution timed out")
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Mission execution timed out. Please try again.",
            )
        except Exception as e:
            log.exception("Unexpected error executing mission")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Internal server error: {str(e)}",
            ) from e


async def _execute_mission_internal(
    mission_request: MissionRequest,
    repository: MissionRepository,
    log: logging.Logger,
) -> MissionResponse:
    """Internal mission execution (called with timeout guard)."""
    # Build mission payload
    mission_payload = {
        "MISSION_ID": mission_request.mission_id,
        "OBJECTIVE": mission_request.objective,
        "CONTEXT": mission_request.context,
        "CONSTRAINTS": mission_request.constraints,
    }

    # Persist request
    repository.save_mission_request(mission_request.mission_id, mission_payload)
    log.debug("Mission request persisted")

    # Execute
    orchestrator = ShogunOrchestrator()
    result = orchestrator.execute_mission(mission_payload)

    # Persist result
    repository.save_mission_result(mission_request.mission_id, result)
    log.debug("Mission result persisted")

    # Map response
    mission_response = _map_orchestrator_result(result)

    if mission_response.status == "SUCCESS":
        log.info(
            "Mission completed successfully",
            extra={"tension_detected": mission_response.tension_detected},
        )
    else:
        log.warning(
            "Mission failed",
            extra={
                "error_type": mission_response.error_type,
                "failed_agent": mission_response.failed_agent,
            },
        )

    return mission_response


@router.get(
    "/{mission_id}",
    response_model=dict[str, Any],
)
async def get_mission(
    mission_id: str,
    request: Request,
    response: Response,
    repository: MissionRepository = Depends(get_mission_repository),
    _auth: None = Depends(require_api_key),
) -> dict[str, Any]:
    """
    Retrieve a stored mission record by ID.

    **Authentication required**: X-API-Key header
    **Rate limited**: Configurable requests per minute per API key
    """
    async with track_active_request():
        request_id = get_request_id(request)
        log = get_correlation_id_logger(logger, request_id)
        log = get_mission_logger(log, mission_id)

        # Phase 4.3: Rate Limiting
        rate_headers = require_rate_limit(request, _get_rate_limit_config())
        for header_name, header_value in rate_headers.items():
            response.headers[header_name] = str(header_value)

        log.info("Mission retrieval started")

        record = repository.get_mission(mission_id)

        if record is None:
            log.warning("Mission not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mission '{mission_id}' not found",
            )

        log.info("Mission retrieved successfully")
        return record


def _map_orchestrator_result(result: dict[str, Any]) -> MissionResponse:
    """Map orchestrator output to MissionResponse schema."""
    mission_status = result.get("STATUS", "UNKNOWN")

    if mission_status == "SUCCESS":
        return MissionResponse(
            mission_id=result["MISSION_ID"],
            status="SUCCESS",
            agent_results=result.get("AGENT_RESULTS"),
            tension_detected=result.get("TENSION_DETECTED", False),
            tension_flags=result.get("TENSION_FLAGS", []),
        )

    elif mission_status == "FAILED":
        return MissionResponse(
            mission_id=result["MISSION_ID"],
            status="FAILED",
            failed_agent=result.get("FAILED_AGENT"),
            error_type=result.get("ERROR_TYPE"),
            error_message=result.get("ERROR_MESSAGE"),
            partial_results=result.get("PARTIAL_RESULTS"),
        )

    else:
        raise ValueError(f"Unknown orchestrator status: {mission_status}")

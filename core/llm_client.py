"""LLM Isolation Layer — Phase 24.

Single interface for all SHOGUN specialist agents.

Interface:
    complete_json(system_prompt, payload, schema, agent="SHOGUN") -> dict

Rules:
    - system_prompt: full instruction (definition + output requirements)
    - payload:       structured input data (serialised to JSON, appended under "## INPUT")
    - schema:        dict with "required" key listing mandatory response fields
    - 1 retry on invalid JSON or missing required fields
    - Raises ValueError on second consecutive failure
    - Stateless. No memory. No streaming.

All SHOGUN specialist agents must call this function, not AIGateway directly.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

# Module-level lazy gateway singleton — not created until first LLM call
_gateway: Any = None


def _get_gateway() -> Any:
    """Lazy AIGateway — instantiated on first call, never at import time."""
    global _gateway
    if _gateway is None:
        from backend.services.ai_gateway import AIGateway
        _gateway = AIGateway()
    return _gateway


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def complete_json(
    system_prompt: str,
    payload: dict,
    schema: dict,
    agent: str = "SHOGUN",
) -> dict:
    """Make one LLM call and return a validated JSON dict.

    Builds a full prompt from system_prompt + JSON-serialised payload.
    Validates the response contains all fields listed in schema["required"].
    Retries exactly once on failure. Raises ValueError after two failures.

    Args:
        system_prompt: Full instruction including output format requirements.
        payload:       Structured input data for the agent to analyse.
        schema:        Dict with "required": [list of field names].
        agent:         Agent name for AIGateway model routing.

    Returns:
        Validated dict parsed from the LLM response.

    Raises:
        ValueError: If response fails validation after 1 retry.
    """
    full_prompt = (
        f"{system_prompt}\n\n"
        f"---\n\n"
        f"## INPUT\n\n"
        f"```json\n{json.dumps(payload, indent=2, default=str)}\n```"
    )

    last_exc: Exception | None = None

    for attempt in range(2):
        try:
            from backend.services.ai_gateway import AIRequest
            request = AIRequest(
                agent=agent,
                task_type="section_generation",
                input_data={"prompt": full_prompt},
                complexity="normal",
                temperature=0.3,
            )
            response = _get_gateway().generate(request)
            data = _extract_json(response.content)
            _validate_schema(data, schema)
            return data
        except (ValueError, KeyError, TypeError) as exc:
            last_exc = exc
            if attempt == 0:
                logger.warning(
                    "LLM response invalid for agent %r (attempt 1): %s — retrying",
                    agent,
                    exc,
                )

    raise ValueError(
        f"LLM response for agent {agent!r} failed schema validation after retry: {last_exc}"
    ) from last_exc


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _extract_json(raw: str) -> dict:
    """Extract the first valid JSON object from an LLM response string."""
    if not raw or not raw.strip():
        raise ValueError("Empty LLM response")

    # Strip markdown fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()

    start = cleaned.find("{")
    if start == -1:
        raise ValueError("No JSON object found in LLM response")

    depth = 0
    for i, ch in enumerate(cleaned[start:], start=start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(cleaned[start : i + 1])

    raise ValueError("Unbalanced JSON braces in LLM response")


def _validate_schema(data: dict, schema: dict) -> None:
    """Check all required fields from schema["required"] are present in data."""
    required = schema.get("required", [])
    missing = [field for field in required if field not in data]
    if missing:
        raise ValueError(f"LLM response missing required fields: {missing}")

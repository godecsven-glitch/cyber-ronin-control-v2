"""Tests for core/llm_client.py — Phase 24 LLM Isolation Layer.

Coverage (7 tests):
  1. Returns validated dict on successful LLM response
  2. Retries exactly once on invalid JSON
  3. Raises ValueError after second consecutive failure
  4. Validates required fields from schema["required"]
  5. Raises ValueError when required fields missing after retry
  6. Raises ValueError on empty LLM response
  7. Passes agent name to AIGateway request

All LLM calls mocked — no real API calls.
"""

import json
from unittest.mock import MagicMock, call, patch

import pytest

import core.llm_client as llm_client


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_gateway_mock(response_content: str):
    """Return a mock AIGateway whose generate() returns the given content."""
    gw = MagicMock()
    gw.generate.return_value.content = response_content
    return gw


def _valid_response(**overrides):
    base = {
        "summary": "Test summary.",
        "structured_output": {"key": "value"},
        "cross_domain_tensions": [],
        "declared_risks": [],
        "validation_gates": {"GATE": "OK"},
        "confidence": 0.9,
        "revision_required": False,
    }
    base.update(overrides)
    return json.dumps(base)


_SCHEMA = {
    "required": [
        "summary",
        "structured_output",
        "cross_domain_tensions",
        "declared_risks",
        "validation_gates",
        "confidence",
        "revision_required",
    ]
}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_returns_dict_on_success(monkeypatch):
    """complete_json returns a validated dict when the LLM responds correctly."""
    gw = _make_gateway_mock(_valid_response())
    monkeypatch.setattr(llm_client, "_gateway", gw)

    result = llm_client.complete_json(
        system_prompt="You are a specialist.",
        payload={"project": "test"},
        schema=_SCHEMA,
        agent="TECHNICAL",
    )

    assert result["summary"] == "Test summary."
    assert result["confidence"] == 0.9
    gw.generate.assert_called_once()


def test_retries_once_on_invalid_json(monkeypatch):
    """complete_json calls the gateway twice when first response is invalid JSON."""
    gw = MagicMock()
    gw.generate.side_effect = [
        MagicMock(content="not json at all"),   # attempt 1: invalid
        MagicMock(content=_valid_response()),   # attempt 2: valid
    ]
    monkeypatch.setattr(llm_client, "_gateway", gw)

    result = llm_client.complete_json(
        system_prompt="You are a specialist.",
        payload={"project": "test"},
        schema=_SCHEMA,
        agent="CREATIVE",
    )

    assert result["summary"] == "Test summary."
    assert gw.generate.call_count == 2


def test_raises_after_second_failure(monkeypatch):
    """complete_json raises ValueError when both attempts return invalid JSON."""
    gw = MagicMock()
    gw.generate.return_value.content = "definitely not json"
    monkeypatch.setattr(llm_client, "_gateway", gw)

    with pytest.raises(ValueError, match="failed schema validation after retry"):
        llm_client.complete_json(
            system_prompt="You are a specialist.",
            payload={"project": "test"},
            schema=_SCHEMA,
            agent="LOGISTICS",
        )

    assert gw.generate.call_count == 2


def test_validates_required_fields_retries_on_missing(monkeypatch):
    """complete_json retries when response is valid JSON but missing required fields."""
    missing_field_response = json.dumps({
        "summary": "Test summary.",
        # missing: structured_output, cross_domain_tensions, etc.
    })
    gw = MagicMock()
    gw.generate.side_effect = [
        MagicMock(content=missing_field_response),  # attempt 1: missing fields
        MagicMock(content=_valid_response()),        # attempt 2: complete
    ]
    monkeypatch.setattr(llm_client, "_gateway", gw)

    result = llm_client.complete_json(
        system_prompt="You are a specialist.",
        payload={"project": "test"},
        schema=_SCHEMA,
        agent="FINANCE",
    )

    assert "structured_output" in result
    assert gw.generate.call_count == 2


def test_raises_on_missing_required_field_after_retry(monkeypatch):
    """complete_json raises ValueError when required fields missing on both attempts."""
    missing_field_response = json.dumps({"summary": "Test only."})
    gw = MagicMock()
    gw.generate.return_value.content = missing_field_response
    monkeypatch.setattr(llm_client, "_gateway", gw)

    with pytest.raises(ValueError, match="failed schema validation after retry"):
        llm_client.complete_json(
            system_prompt="You are a specialist.",
            payload={"project": "test"},
            schema=_SCHEMA,
            agent="COMMUNICATION",
        )

    assert gw.generate.call_count == 2


def test_raises_on_empty_response(monkeypatch):
    """complete_json raises ValueError when LLM returns empty content."""
    gw = MagicMock()
    gw.generate.return_value.content = ""
    monkeypatch.setattr(llm_client, "_gateway", gw)

    with pytest.raises(ValueError):
        llm_client.complete_json(
            system_prompt="You are a specialist.",
            payload={"project": "test"},
            schema=_SCHEMA,
            agent="TECHNICAL",
        )


def test_passes_agent_name_to_gateway(monkeypatch):
    """complete_json sets the agent field on the AIRequest correctly."""
    from backend.services.ai_gateway import AIRequest

    gw = _make_gateway_mock(_valid_response())
    monkeypatch.setattr(llm_client, "_gateway", gw)

    llm_client.complete_json(
        system_prompt="You are KAITO.",
        payload={"project": "test"},
        schema=_SCHEMA,
        agent="TECHNICAL",
    )

    call_args = gw.generate.call_args
    request: AIRequest = call_args[0][0]
    assert request.agent == "TECHNICAL"

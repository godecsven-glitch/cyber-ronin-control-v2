"""Response parser and schema validator for agent outputs."""

import re
from typing import Any

from core.exceptions import SchemaValidationError


REQUIRED_FIELDS = [
    "MISSION_ID",
    "AGENT_NAME",
    "DOMAIN_SCOPE_CONFIRMATION",
    "PRIMARY_OUTPUT",
    "ASSUMPTIONS",
    "CONSTRAINTS_DETECTED",
    "RISK_FLAGS",
    "CROSS_DOMAIN_TENSION",
    "REVISION_REQUIRED",
    "CONFIDENCE_SCORE",
]


class ResponseParser:
    """Validates and parses agent responses against RESPONSE SCHEMA 1.0."""

    @staticmethod
    def parse(raw_response: str) -> dict[str, Any]:
        """
        Parse structured response from agent.

        Enforces RESPONSE SCHEMA 1.0 compliance.
        Raises SchemaValidationError if invalid.
        """
        if not raw_response or not raw_response.strip():
            raise SchemaValidationError(
                "Empty response received",
                raw_response=raw_response,
            )

        parsed = ResponseParser._extract_fields(raw_response)
        missing = ResponseParser._validate_required_fields(parsed)

        if missing:
            raise SchemaValidationError(
                f"Missing required fields: {', '.join(missing)}",
                missing_fields=missing,
                raw_response=raw_response,
            )

        malformed = ResponseParser._validate_field_formats(parsed)

        if malformed:
            raise SchemaValidationError(
                f"Malformed fields: {', '.join(malformed)}",
                malformed_fields=malformed,
                raw_response=raw_response,
            )

        return parsed

    @staticmethod
    def _extract_fields(response: str) -> dict[str, str]:
        """Extract field:value pairs from response text."""
        fields = {}

        for field in REQUIRED_FIELDS:
            pattern = rf"{field}:\s*(.+?)(?=\n[A-Z_]+:|$)"
            match = re.search(pattern, response, re.DOTALL)

            if match:
                fields[field] = match.group(1).strip()

        return fields

    @staticmethod
    def _validate_required_fields(parsed: dict[str, str]) -> list[str]:
        """Return list of missing required fields."""
        return [field for field in REQUIRED_FIELDS if field not in parsed]

    @staticmethod
    def _validate_field_formats(parsed: dict[str, str]) -> list[str]:
        """Validate field content formats. Returns malformed field names."""
        malformed = []

        if "CONFIDENCE_SCORE" in parsed:
            try:
                score = float(parsed["CONFIDENCE_SCORE"])
                if not (0.0 <= score <= 1.0):
                    malformed.append("CONFIDENCE_SCORE")
            except ValueError:
                malformed.append("CONFIDENCE_SCORE")

        if "REVISION_REQUIRED" in parsed:
            value = parsed["REVISION_REQUIRED"].strip().upper()
            if value not in ("YES", "NO"):
                malformed.append("REVISION_REQUIRED")

        if "RISK_FLAGS" in parsed:
            value = parsed["RISK_FLAGS"].strip().upper()
            if not any(color in value for color in ("RED", "YELLOW", "GREEN")):
                malformed.append("RISK_FLAGS")

        return malformed

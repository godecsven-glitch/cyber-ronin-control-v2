"""Structured timestamp schema for Phase 23E — Timezone Infrastructure.

TimestampSchema is embedded in API responses wherever a datetime field needs
to be displayed in the caller's local timezone.

It carries three fields:
  utc      — the stored UTC value as ISO 8601 (never mutated)
  local    — the same instant converted to the resolved display timezone
  timezone — the IANA identifier used for the conversion

Example:
  {
    "utc":      "2026-02-19T09:00:00+00:00",
    "local":    "2026-02-19T10:00:00+01:00",
    "timezone": "Europe/Berlin"
  }

The UTC value is always authoritative. local is for display only.
"""

from pydantic import BaseModel, ConfigDict


class TimestampSchema(BaseModel):
    """Structured representation of a UTC datetime with local conversion.

    Included in API responses alongside (not replacing) the raw UTC datetime
    field — backward compatible.
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "utc": "2026-02-19T09:00:00+00:00",
                "local": "2026-02-19T10:00:00+01:00",
                "timezone": "Europe/Berlin"
            }
        }
    )

    utc: str       # ISO 8601 UTC string
    local: str     # ISO 8601 string in the resolved display timezone
    timezone: str  # IANA timezone identifier, e.g. "Europe/Berlin"

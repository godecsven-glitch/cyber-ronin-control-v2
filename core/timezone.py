"""Timezone conversion utilities for the production layer.

All timestamps are stored in UTC.
This module handles conversion between UTC and production-local time
at the service layer boundary — never inside DB models or scoring engines.

Uses Python 3.9+ stdlib zoneinfo. No pytz. No third-party dependencies.
"""

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo


def to_utc(local_dt: datetime, production_tz: str) -> datetime:
    """
    Convert a local datetime to UTC.

    If local_dt is naive (no tzinfo), it is assumed to be in production_tz.
    If local_dt is already timezone-aware, it is converted directly to UTC
    without re-interpretation (the tzinfo it carries is authoritative).

    Args:
        local_dt: The datetime to convert. May be naive or aware.
        production_tz: IANA timezone string, e.g. "Europe/Berlin", "America/New_York".

    Returns:
        A timezone-aware datetime in UTC.
    """
    if local_dt.tzinfo is None:
        local_dt = local_dt.replace(tzinfo=ZoneInfo(production_tz))
    return local_dt.astimezone(ZoneInfo("UTC"))


def from_utc(utc_dt: datetime, production_tz: str) -> datetime:
    """
    Convert a UTC datetime to the given production timezone.

    Args:
        utc_dt: A timezone-aware datetime (should be UTC).
        production_tz: IANA timezone string, e.g. "Europe/Berlin".

    Returns:
        A timezone-aware datetime in the production timezone.
    """
    return utc_dt.astimezone(ZoneInfo(production_tz))


def format_timestamp(dt_utc: datetime, timezone_str: str) -> dict[str, Any]:
    """Format a UTC datetime as a structured timestamp object for API responses.

    Returns a dict with three keys:
      utc      — ISO 8601 string of the original UTC value (unchanged)
      local    — ISO 8601 string converted to the given timezone
      timezone — the IANA timezone string used for the local conversion

    The stored UTC value is never mutated. This function is read-only at
    response serialization time.

    Args:
        dt_utc:       A timezone-aware UTC datetime.
        timezone_str: IANA timezone string, e.g. "Europe/Berlin", "UTC".

    Returns:
        {"utc": str, "local": str, "timezone": str}
    """
    local_dt = from_utc(dt_utc, timezone_str)
    return {
        "utc": dt_utc.isoformat(),
        "local": local_dt.isoformat(),
        "timezone": timezone_str,
    }

"""Tests for core/timezone.py — 6 UTC conversion tests.

Uses stdlib zoneinfo. Covers winter/summer DST, naive input, aware input.
No DB. No mocking. Pure function tests.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from core.timezone import from_utc, to_utc


# ===========================================================================
# to_utc — LOCAL → UTC
# ===========================================================================


def test_to_utc_cet_winter():
    """14:00 CET (UTC+1, winter) → 13:00 UTC."""
    cet = ZoneInfo("Europe/Berlin")
    local_dt = datetime(2026, 1, 15, 14, 0, 0, tzinfo=cet)  # aware, winter
    result = to_utc(local_dt, "Europe/Berlin")
    assert result.hour == 13
    assert result.tzinfo == ZoneInfo("UTC")


def test_to_utc_cest_summer_dst():
    """14:00 CEST (UTC+2, summer DST) → 12:00 UTC."""
    cest = ZoneInfo("Europe/Berlin")
    local_dt = datetime(2026, 7, 15, 14, 0, 0, tzinfo=cest)  # aware, summer
    result = to_utc(local_dt, "Europe/Berlin")
    assert result.hour == 12
    assert result.tzinfo == ZoneInfo("UTC")


def test_to_utc_naive_input_assumes_production_tz():
    """Naive 14:00 → auto-assumed CET → 13:00 UTC (winter date)."""
    naive_dt = datetime(2026, 1, 15, 14, 0, 0)  # no tzinfo
    result = to_utc(naive_dt, "Europe/Berlin")
    assert result.hour == 13
    assert result.tzinfo == ZoneInfo("UTC")


def test_to_utc_aware_input_not_reinterpreted():
    """An already-aware UTC datetime stays 14:00 UTC regardless of tz arg.

    The tzinfo it carries is authoritative — we never re-interpret it
    through production_tz.
    """
    utc_dt = datetime(2026, 1, 15, 14, 0, 0, tzinfo=timezone.utc)  # already UTC
    result = to_utc(utc_dt, "America/New_York")  # tz arg must be ignored
    assert result.hour == 14
    assert result.tzinfo == ZoneInfo("UTC")


# ===========================================================================
# from_utc — UTC → LOCAL
# ===========================================================================


def test_from_utc_to_cet_winter():
    """13:00 UTC → 14:00 CET (UTC+1, winter)."""
    utc_dt = datetime(2026, 1, 15, 13, 0, 0, tzinfo=timezone.utc)
    result = from_utc(utc_dt, "Europe/Berlin")
    assert result.hour == 14
    assert result.tzinfo == ZoneInfo("Europe/Berlin")


def test_from_utc_to_cest_summer():
    """12:00 UTC → 14:00 CEST (UTC+2, summer DST)."""
    utc_dt = datetime(2026, 7, 15, 12, 0, 0, tzinfo=timezone.utc)
    result = from_utc(utc_dt, "Europe/Berlin")
    assert result.hour == 14
    assert result.tzinfo == ZoneInfo("Europe/Berlin")

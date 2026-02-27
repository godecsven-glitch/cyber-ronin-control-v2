"""Tests for the usage log service (Phase 22 — append-only billing trail)."""

import uuid
from unittest.mock import MagicMock, call, patch

import pytest

from backend.services.usage_log_service import write_usage_log


class TestWriteUsageLog:
    def test_writes_entry_to_db(self):
        """Successful write creates one UsageLog row and commits."""
        org_id = uuid.uuid4()
        mock_session = MagicMock()
        mock_factory = MagicMock(return_value=mock_session)

        with (
            patch("database.base.get_session_factory", return_value=mock_factory),
            patch("database.models.UsageLog") as MockUsageLog,
        ):
            write_usage_log(
                org_id=org_id,
                endpoint="/call-sheets/some-id/publish",
                resource_type="publish",
                project_id="some-id",
            )

        mock_session.add.assert_called_once()
        mock_session.commit.assert_called_once()
        mock_session.close.assert_called_once()

    def test_never_raises_on_db_error(self):
        """If the DB write fails, write_usage_log swallows the exception."""
        org_id = uuid.uuid4()

        with patch(
            "database.base.get_session_factory",
            side_effect=Exception("DB unavailable"),
        ):
            # Must not raise
            write_usage_log(
                org_id=org_id,
                endpoint="/call-sheets/id/publish",
                resource_type="publish",
            )

    def test_session_closed_even_on_commit_error(self):
        """DB session is always closed, even when commit raises."""
        org_id = uuid.uuid4()
        mock_session = MagicMock()
        mock_session.commit.side_effect = RuntimeError("commit failed")
        mock_factory = MagicMock(return_value=mock_session)

        with (
            patch("database.base.get_session_factory", return_value=mock_factory),
            patch("database.models.UsageLog"),
        ):
            write_usage_log(
                org_id=org_id,
                endpoint="/call-sheets/id/publish",
                resource_type="publish",
            )

        # close() must always be called
        mock_session.close.assert_called_once()

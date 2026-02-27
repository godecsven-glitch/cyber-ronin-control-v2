"""Tests for MissionRepository implementations."""

import json
import tempfile
from pathlib import Path

import pytest

from services.mission_repository import (
    FileBasedMissionRepository,
    InMemoryMissionRepository,
)


class TestInMemoryMissionRepository:
    """Tests for InMemoryMissionRepository."""

    @pytest.fixture
    def repo(self):
        """Fresh repository for each test."""
        repository = InMemoryMissionRepository()
        repository.clear()
        yield repository
        repository.clear()

    def test_save_and_get_request(self, repo):
        """Can save and retrieve mission request."""
        payload = {
            "MISSION_ID": "TEST-001",
            "OBJECTIVE": "Plan documentary",
            "CONTEXT": "Tokyo shoot",
            "CONSTRAINTS": {"budget": "50k"},
        }

        repo.save_mission_request("TEST-001", payload)
        record = repo.get_mission("TEST-001")

        assert record is not None
        assert record["mission_id"] == "TEST-001"
        assert record["request"] == payload

    def test_save_and_get_result(self, repo):
        """Can save and retrieve mission result."""
        report = {
            "MISSION_ID": "TEST-002",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {"AKIRA": {"risk": "low"}},
        }

        repo.save_mission_result("TEST-002", report)
        record = repo.get_mission("TEST-002")

        assert record is not None
        assert record["result"] == report

    def test_save_request_then_result(self, repo):
        """Can save request then result for same mission."""
        payload = {"MISSION_ID": "TEST-003", "OBJECTIVE": "Test"}
        report = {"MISSION_ID": "TEST-003", "STATUS": "SUCCESS"}

        repo.save_mission_request("TEST-003", payload)
        repo.save_mission_result("TEST-003", report)

        record = repo.get_mission("TEST-003")
        assert record["request"] == payload
        assert record["result"] == report

    def test_get_missing_mission_returns_none(self, repo):
        """Getting non-existent mission returns None."""
        record = repo.get_mission("NONEXISTENT")
        assert record is None

    def test_returned_record_is_copy(self, repo):
        """Returned record is deep copy (external mutation doesn't affect storage)."""
        payload = {"MISSION_ID": "TEST-004", "OBJECTIVE": "Original"}
        repo.save_mission_request("TEST-004", payload)

        record = repo.get_mission("TEST-004")
        record["request"]["OBJECTIVE"] = "Modified"

        # Fetch again - should still be original
        record2 = repo.get_mission("TEST-004")
        assert record2["request"]["OBJECTIVE"] == "Original"

    def test_clear_removes_all(self, repo):
        """Clear removes all stored missions."""
        repo.save_mission_request("A", {"test": "a"})
        repo.save_mission_request("B", {"test": "b"})

        assert repo.count() == 2

        repo.clear()

        assert repo.count() == 0
        assert repo.get_mission("A") is None
        assert repo.get_mission("B") is None


class TestFileBasedMissionRepository:
    """Tests for FileBasedMissionRepository."""

    @pytest.fixture
    def repo(self):
        """Fresh file-based repository in temp directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repository = FileBasedMissionRepository(tmpdir)
            yield repository

    def test_save_and_get_request(self, repo):
        """Can save and retrieve mission request from file."""
        payload = {
            "MISSION_ID": "TEST-001",
            "OBJECTIVE": "Plan documentary",
            "CONTEXT": "Tokyo shoot",
        }

        repo.save_mission_request("TEST-001", payload)
        record = repo.get_mission("TEST-001")

        assert record is not None
        assert record["mission_id"] == "TEST-001"
        assert record["request"] == payload

    def test_save_and_get_result(self, repo):
        """Can save and retrieve mission result from file."""
        report = {
            "MISSION_ID": "TEST-002",
            "STATUS": "FAILED",
            "FAILED_AGENT": "AKIRA",
        }

        repo.save_mission_result("TEST-002", report)
        record = repo.get_mission("TEST-002")

        assert record is not None
        assert record["result"] == report

    def test_persists_to_actual_file(self, repo):
        """Data is actually written to filesystem."""
        payload = {"MISSION_ID": "TEST-003", "OBJECTIVE": "Verify file"}

        repo.save_mission_request("TEST-003", payload)

        # Check file exists
        file_path = repo._get_file_path("TEST-003")
        assert file_path.exists()

        # Verify JSON content
        with open(file_path, "r") as f:
            data = json.load(f)
        assert data["request"] == payload

    def test_get_missing_mission_returns_none(self, repo):
        """Getting non-existent mission returns None."""
        record = repo.get_mission("NONEXISTENT")
        assert record is None

    def test_filename_sanitization(self, repo):
        """Mission IDs with special characters are sanitized for filesystem."""
        # Mission ID with characters that could be problematic on Windows/Unix
        mission_id = "test/../mission|<>:*?"
        payload = {"test": "data"}

        repo.save_mission_request(mission_id, payload)
        record = repo.get_mission(mission_id)

        assert record is not None
        assert record["request"] == payload

        # File should exist with sanitized name (special chars replaced with underscores)
        # "test/../mission|<>:*?" -> "test____mission______"
        safe_id = "test____mission______"
        file_path = repo._storage_dir / f"{safe_id}.json"
        assert file_path.exists()


class TestRepositoryInterface:
    """Tests that both implementations satisfy the interface contract."""

    @pytest.fixture(params=[InMemoryMissionRepository, FileBasedMissionRepository])
    def repo(self, request):
        """Parametrized fixture providing both implementations."""
        if request.param == InMemoryMissionRepository:
            repository = request.param()
            repository.clear()
            yield repository
            repository.clear()
        else:
            with tempfile.TemporaryDirectory() as tmpdir:
                yield request.param(tmpdir)

    def test_interface_compliance_save_request(self, repo):
        """Both implementations can save mission request."""
        payload = {"MISSION_ID": "INT-001", "OBJECTIVE": "Interface test"}
        # Should not raise
        repo.save_mission_request("INT-001", payload)

    def test_interface_compliance_save_result(self, repo):
        """Both implementations can save mission result."""
        report = {"MISSION_ID": "INT-002", "STATUS": "SUCCESS"}
        # Should not raise
        repo.save_mission_result("INT-002", report)

    def test_interface_compliance_get_mission(self, repo):
        """Both implementations can retrieve mission."""
        # Returns None for missing
        assert repo.get_mission("MISSING") is None

        # Returns dict for existing
        repo.save_mission_request("INT-003", {"test": "data"})
        record = repo.get_mission("INT-003")
        assert isinstance(record, dict)

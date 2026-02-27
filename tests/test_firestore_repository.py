"""Tests for FirestoreMissionRepository.

These tests mock Firestore to avoid requiring actual GCP credentials.
"""

import pytest
from unittest.mock import MagicMock, patch, Mock
from datetime import datetime, timezone

from services.firestore_repository import FirestoreMissionRepository
from core.exceptions import AgentExecutionError


class TestFirestoreRepositoryInitialization:
    """Test repository initialization."""

    def test_init_with_project_id(self):
        """Can initialize with explicit project ID."""
        with patch("services.firestore_repository.firestore.Client"):
            repo = FirestoreMissionRepository(project_id="test-project")
            assert repo.project_id == "test-project"

    def test_init_requires_project_id(self):
        """Initialization fails without project ID."""
        with patch("services.firestore_repository.get_config") as mock_config:
            mock_config.return_value.firestore_project_id = None
            with pytest.raises(ValueError, match="Firestore project ID is required"):
                FirestoreMissionRepository(project_id=None)


class TestFirestoreRepositorySave:
    """Test save operations."""

    @pytest.fixture
    def mock_firestore(self):
        """Create mocked Firestore client."""
        with patch("services.firestore_repository.firestore.Client") as mock_client:
            mock_db = MagicMock()
            mock_collection = MagicMock()
            mock_doc = MagicMock()
            
            mock_client.return_value = mock_db
            mock_db.collection.return_value = mock_collection
            mock_collection.document.return_value = mock_doc
            
            yield {
                "client": mock_client,
                "db": mock_db,
                "collection": mock_collection,
                "doc": mock_doc,
            }

    def test_save_mission_request(self, mock_firestore):
        """Save request creates document with correct structure."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]

        payload = {
            "MISSION_ID": "test-001",
            "OBJECTIVE": "Test mission",
        }

        repo.save_mission_request("test-001", payload)

        # Verify document was created
        mock_firestore["collection"].document.assert_called_once_with("test-001")
        mock_firestore["doc"].set.assert_called_once()

        # Check document structure
        call_args = mock_firestore["doc"].set.call_args
        document = call_args[0][0]
        
        assert document["mission_id"] == "test-001"
        assert document["request"] == payload
        assert document["status"] == "pending"
        assert "created_at" in document
        assert "updated_at" in document
        assert "metadata" in document

    def test_save_mission_result(self, mock_firestore):
        """Save result updates document."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]

        report = {
            "MISSION_ID": "test-001",
            "STATUS": "SUCCESS",
            "AGENT_RESULTS": {},
        }

        repo.save_mission_result("test-001", report)

        # Verify update was called
        mock_firestore["doc"].update.assert_called_once()

        # Check update fields
        call_args = mock_firestore["doc"].update.call_args
        updates = call_args[0][0]
        
        assert updates["result"] == report
        assert updates["status"] == "success"
        assert "updated_at" in updates

    def test_save_result_creates_orphan_if_no_prior_request(self, mock_firestore):
        """Save result creates document even if request missing."""
        from google.api_core.exceptions import NotFound
        
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        # Make update raise NotFound
        mock_firestore["doc"].update.side_effect = NotFound("Document not found")

        report = {
            "MISSION_ID": "test-001",
            "STATUS": "SUCCESS",
        }

        repo.save_mission_result("test-001", report)

        # Verify set was called to create orphan document
        mock_firestore["doc"].set.assert_called_once()


class TestFirestoreRepositoryGet:
    """Test get operations."""

    @pytest.fixture
    def mock_firestore(self):
        """Create mocked Firestore client."""
        with patch("services.firestore_repository.firestore.Client") as mock_client:
            mock_db = MagicMock()
            mock_collection = MagicMock()
            mock_doc = MagicMock()
            
            mock_client.return_value = mock_db
            mock_db.collection.return_value = mock_collection
            mock_collection.document.return_value = mock_doc
            
            yield {
                "client": mock_client,
                "db": mock_db,
                "collection": mock_collection,
                "doc": mock_doc,
            }

    def test_get_existing_mission(self, mock_firestore):
        """Get returns mission data if exists."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]

        # Mock document exists
        mock_doc_snapshot = MagicMock()
        mock_doc_snapshot.exists = True
        mock_doc_snapshot.to_dict.return_value = {
            "mission_id": "test-001",
            "status": "success",
            "request": {"MISSION_ID": "test-001"},
        }
        mock_firestore["doc"].get.return_value = mock_doc_snapshot

        result = repo.get_mission("test-001")

        assert result is not None
        assert result["mission_id"] == "test-001"
        assert result["status"] == "success"

    def test_get_missing_mission_returns_none(self, mock_firestore):
        """Get returns None if mission not found."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]

        # Mock document doesn't exist
        mock_doc_snapshot = MagicMock()
        mock_doc_snapshot.exists = False
        mock_firestore["doc"].get.return_value = mock_doc_snapshot

        result = repo.get_mission("test-001")

        assert result is None


class TestFirestoreErrorMapping:
    """Test Firestore error mapping to domain errors."""

    @pytest.fixture
    def mock_firestore(self):
        """Create mocked Firestore client."""
        with patch("services.firestore_repository.firestore.Client") as mock_client:
            mock_db = MagicMock()
            mock_collection = MagicMock()
            mock_doc = MagicMock()
            
            mock_client.return_value = mock_db
            mock_db.collection.return_value = mock_collection
            mock_collection.document.return_value = mock_doc
            
            yield {
                "client": mock_client,
                "db": mock_db,
                "collection": mock_collection,
                "doc": mock_doc,
            }

    def test_not_found_error_mapping(self, mock_firestore):
        """NotFound maps to mission not found error."""
        from google.api_core.exceptions import NotFound
        
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        mock_firestore["doc"].get.side_effect = NotFound("Document not found")

        with pytest.raises(AgentExecutionError) as exc_info:
            repo.get_mission("test-001")

        assert "not found" in str(exc_info.value).lower()

    def test_permission_denied_error_mapping(self, mock_firestore):
        """PermissionDenied maps to unauthorized error."""
        from google.api_core.exceptions import PermissionDenied
        
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        mock_firestore["doc"].set.side_effect = PermissionDenied("Access denied")

        with pytest.raises(AgentExecutionError) as exc_info:
            repo.save_mission_request("test-001", {})

        assert "permission denied" in str(exc_info.value).lower()

    def test_service_unavailable_error_mapping(self, mock_firestore):
        """ServiceUnavailable maps to service unavailable error."""
        from google.api_core.exceptions import ServiceUnavailable
        
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        mock_firestore["doc"].get.side_effect = ServiceUnavailable("Service down")

        with pytest.raises(AgentExecutionError) as exc_info:
            repo.get_mission("test-001")

        assert "unavailable" in str(exc_info.value).lower()

    def test_deadline_exceeded_error_mapping(self, mock_firestore):
        """DeadlineExceeded maps to timeout error."""
        from google.api_core.exceptions import DeadlineExceeded
        
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        mock_firestore["doc"].set.side_effect = DeadlineExceeded("Timeout")

        with pytest.raises(AgentExecutionError) as exc_info:
            repo.save_mission_request("test-001", {})

        assert "timeout" in str(exc_info.value).lower()


class TestFirestoreHealthCheck:
    """Test Firestore health check."""

    @pytest.fixture
    def mock_firestore(self):
        """Create mocked Firestore client."""
        with patch("services.firestore_repository.firestore.Client") as mock_client:
            mock_db = MagicMock()
            mock_collection = MagicMock()
            
            mock_client.return_value = mock_db
            mock_db.collection.return_value = mock_collection
            
            yield {
                "client": mock_client,
                "db": mock_db,
                "collection": mock_collection,
            }

    def test_health_check_success(self, mock_firestore):
        """Health check passes when Firestore is accessible."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        # Mock successful stream
        mock_firestore["collection"].limit.return_value.stream.return_value = []

        healthy, message = repo.check_health()

        assert healthy is True
        assert "healthy" in message.lower()

    def test_health_check_failure(self, mock_firestore):
        """Health check fails when Firestore is inaccessible."""
        repo = FirestoreMissionRepository(project_id="test-project")
        repo._db = mock_firestore["db"]
        repo._collection = mock_firestore["collection"]
        
        # Mock failed stream
        mock_firestore["collection"].limit.return_value.stream.side_effect = Exception("Connection failed")

        healthy, message = repo.check_health()

        assert healthy is False
        assert "unavailable" in message.lower()

"""Mission persistence abstraction with swappable backends."""

import json
import threading
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class MissionRepository(ABC):
    """
    Abstract interface for mission persistence.

    Responsibilities:
    - Store mission requests (input)
    - Store mission results (output)
    - Retrieve complete mission record by ID

    Design:
    - Abstract base class enables backend swapping
    - In-memory for deterministic tests
    - File-based for local persistence
    - Firestore for production (future)

    Contract:
    - All methods are thread-safe
    - get_mission returns None if not found
    - No exceptions on save operations (implementation must handle)
    """

    @abstractmethod
    def save_mission_request(
        self, mission_id: str, mission_payload: dict[str, Any]
    ) -> None:
        """
        Store the original mission request.

        Args:
            mission_id: Unique mission identifier
            mission_payload: The mission request payload from API
        """
        pass

    @abstractmethod
    def save_mission_result(
        self, mission_id: str, mission_report: dict[str, Any]
    ) -> None:
        """
        Store the mission execution result.

        Args:
            mission_id: Unique mission identifier
            mission_report: The orchestrator's mission report
        """
        pass

    @abstractmethod
    def get_mission(self, mission_id: str) -> dict[str, Any] | None:
        """
        Retrieve complete mission record by ID.

        Returns:
            Combined record with 'request' and 'result' keys,
            or None if mission_id not found.
        """
        pass


class InMemoryMissionRepository(MissionRepository):
    """
    In-memory implementation for deterministic testing.

    Thread-safe using RLock.
    Data is lost on process restart (by design).
    """

    def __init__(self):
        """Initialize empty storage with thread lock."""
        self._storage: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

    def save_mission_request(
        self, mission_id: str, mission_payload: dict[str, Any]
    ) -> None:
        """Store mission request in memory."""
        with self._lock:
            if mission_id not in self._storage:
                self._storage[mission_id] = {}
            self._storage[mission_id]["request"] = mission_payload
            self._storage[mission_id]["mission_id"] = mission_id

    def save_mission_result(
        self, mission_id: str, mission_report: dict[str, Any]
    ) -> None:
        """Store mission result in memory."""
        with self._lock:
            if mission_id not in self._storage:
                self._storage[mission_id] = {}
            self._storage[mission_id]["result"] = mission_report
            self._storage[mission_id]["mission_id"] = mission_id

    def get_mission(self, mission_id: str) -> dict[str, Any] | None:
        """Retrieve mission record from memory."""
        with self._lock:
            record = self._storage.get(mission_id)
            if record is None:
                return None
            # Return deep copy to prevent external mutation
            return json.loads(json.dumps(record))

    def clear(self) -> None:
        """Clear all stored missions (test utility)."""
        with self._lock:
            self._storage.clear()

    def count(self) -> int:
        """Return count of stored missions (test utility)."""
        with self._lock:
            return len(self._storage)


class FileBasedMissionRepository(MissionRepository):
    """
    File-based JSON storage for local persistence.

    Each mission stored as separate JSON file.
    Suitable for single-instance deployments.
    """

    def __init__(self, storage_dir: str | Path):
        """
        Initialize with storage directory.

        Args:
            storage_dir: Directory path for JSON files
        """
        self._storage_dir = Path(storage_dir)
        self._storage_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def _get_file_path(self, mission_id: str) -> Path:
        """Get file path for mission record."""
        # Sanitize mission_id for filesystem safety
        # Allow alphanumeric, hyphen, underscore; replace others with underscore
        safe_chars = []
        for c in mission_id:
            if c.isalnum() or c in "-_":
                safe_chars.append(c)
            else:
                safe_chars.append("_")
        safe_id = "".join(safe_chars)
        # Ensure we don't have an empty filename
        if not safe_id:
            safe_id = "unnamed_mission"
        return self._storage_dir / f"{safe_id}.json"

    def save_mission_request(
        self, mission_id: str, mission_payload: dict[str, Any]
    ) -> None:
        """Store mission request to file."""
        with self._lock:
            file_path = self._get_file_path(mission_id)

            # Load existing or create new
            if file_path.exists():
                with open(file_path, "r", encoding="utf-8") as f:
                    record = json.load(f)
            else:
                record = {"mission_id": mission_id}

            record["request"] = mission_payload

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2, ensure_ascii=False)

    def save_mission_result(
        self, mission_id: str, mission_report: dict[str, Any]
    ) -> None:
        """Store mission result to file."""
        with self._lock:
            file_path = self._get_file_path(mission_id)

            # Load existing or create new
            if file_path.exists():
                with open(file_path, "r", encoding="utf-8") as f:
                    record = json.load(f)
            else:
                record = {"mission_id": mission_id}

            record["result"] = mission_report

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2, ensure_ascii=False)

    def get_mission(self, mission_id: str) -> dict[str, Any] | None:
        """Retrieve mission record from file."""
        with self._lock:
            file_path = self._get_file_path(mission_id)

            if not file_path.exists():
                return None

            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)

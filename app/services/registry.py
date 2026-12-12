from __future__ import annotations

import threading
import time
from typing import Any


class JobRegistry:
    """Thread-safe, in-memory state for local download jobs."""

    def __init__(self) -> None:
        self._jobs: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

    def active_count(self) -> int:
        with self._lock:
            return sum(job["status"] in {"queued", "downloading", "processing"} for job in self._jobs.values())

    def create(self, job_id: str, title: str) -> dict[str, Any]:
        now = time.time()
        job = {
            "id": job_id,
            "title": title,
            "status": "queued",
            "progress": 0,
            "speed": None,
            "eta": None,
            "error": None,
            "file_path": None,
            "created_at": now,
            "updated_at": now,
        }
        with self._lock:
            self._jobs[job_id] = job
        return dict(job)

    def update(self, job_id: str, **changes: Any) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job.update(changes, updated_at=time.time())

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            job = self._jobs.get(job_id)
            return dict(job) if job else None


jobs = JobRegistry()

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any

from redis import Redis
from rq import Queue
from rq.registry import StartedJobRegistry

from app.config import (
    JOB_RETENTION_SECONDS,
    JOB_TIMEOUT_SECONDS,
    QUEUE_NAME,
    REDIS_URL,
)


class JobRegistry:
    """Redis-backed queue and job metadata shared by web and worker processes."""

    def __init__(self) -> None:
        # RQ stores binary serialized job payloads; do not enable decode_responses on this client.
        self.connection = Redis.from_url(REDIS_URL)
        self.text_connection = Redis.from_url(REDIS_URL, decode_responses=True)
        self.queue = Queue(QUEUE_NAME, connection=self.connection, default_timeout=JOB_TIMEOUT_SECONDS)

    def ping(self) -> bool:
        return bool(self.text_connection.ping())

    def active_count(self) -> int:
        started = self.queue.started_job_registry.count
        return int(self.queue.count) + int(started)

    def consume_limit(self, category: str, identity: str, limit: int, window_seconds: int) -> bool:
        """Apply a fixed-window limit without persisting raw client IP addresses."""
        digest = hashlib.sha256(identity.encode("utf-8", errors="ignore")).hexdigest()
        now = datetime.now(timezone.utc)
        if window_seconds >= 86400:
            bucket = now.strftime("%Y-%m-%d")
        else:
            bucket = now.strftime("%Y-%m-%d-%H")
        key = f"vidown:limit:{category}:{bucket}:{digest}"
        pipe = self.text_connection.pipeline()
        pipe.incr(key)
        pipe.expire(key, window_seconds + 60)
        count, _ = pipe.execute()
        return int(count) <= limit

    def enqueue(self, job_id: str, title: str, request_data: dict[str, Any]) -> None:
        key = self._key(job_id)
        self.text_connection.hset(
            key,
            mapping={
                "id": job_id,
                "title": title[:240],
                "status": "queued",
                "progress": "0",
                "speed": "",
                "eta": "",
                "error": "",
                "file_path": "",
            },
        )
        self.text_connection.expire(key, JOB_RETENTION_SECONDS)
        try:
            self.queue.enqueue(
                "app.services.downloader.run_download_job",
                job_id,
                request_data,
                job_id=job_id,
                job_timeout=JOB_TIMEOUT_SECONDS,
                result_ttl=JOB_RETENTION_SECONDS,
                failure_ttl=JOB_RETENTION_SECONDS,
                ttl=JOB_RETENTION_SECONDS,
            )
        except Exception:
            self.text_connection.delete(key)
            raise

    def update(self, job_id: str, **changes: Any) -> None:
        if not changes:
            return
        safe_changes = {
            name: "" if value is None else str(value)
            for name, value in changes.items()
            if name in {"status", "progress", "speed", "eta", "error", "file_path", "title"}
        }
        if safe_changes:
            key = self._key(job_id)
            self.text_connection.hset(key, mapping=safe_changes)
            self.text_connection.expire(key, JOB_RETENTION_SECONDS)

    def get(self, job_id: str) -> dict[str, Any] | None:
        data = self.text_connection.hgetall(self._key(job_id))
        if not data:
            return None

        # Recover a job whose worker exited unexpectedly instead of leaving it stuck as "downloading".
        rq_job = self.queue.fetch_job(job_id)
        if rq_job is not None:
            rq_status = rq_job.get_status(refresh=True)
            rq_status_name = getattr(rq_status, "value", str(rq_status))
            if rq_status_name == "failed" and data.get("status") not in {"completed", "failed"}:
                data["status"] = "failed"
                data["error"] = "O processamento foi interrompido. Tente novamente."
                self.update(job_id, status="failed", error=data["error"])

        data["progress"] = int(float(data.get("progress") or 0))
        for field in ("speed", "eta"):
            try:
                data[field] = float(data[field]) if data.get(field) else None
            except (TypeError, ValueError):
                data[field] = None
        for field in ("error", "file_path"):
            data[field] = data.get(field) or None
        return data

    @staticmethod
    def _key(job_id: str) -> str:
        return f"vidown:job:{job_id}"


jobs = JobRegistry()

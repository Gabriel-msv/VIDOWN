from __future__ import annotations

from uuid import uuid4

from app.services.registry import jobs


def test_job_state_and_queue_are_shared_through_redis():
    job_id = f"test-{uuid4().hex}"
    jobs.enqueue(
        job_id,
        "Teste de persistência",
        {
            "url": "https://youtu.be/test123",
            "quality": "best",
            "output_format": "mp4",
            "start_seconds": None,
            "end_seconds": None,
        },
    )

    stored = jobs.get(job_id)
    assert stored is not None
    assert stored["id"] == job_id
    assert stored["title"] == "Teste de persistência"
    assert stored["status"] == "queued"
    assert jobs.queue.fetch_job(job_id) is not None


def test_rate_limit_counts_requests_without_storing_raw_identity():
    identity = f"ci-test-{uuid4().hex}"

    assert jobs.consume_limit("unit-test", identity, limit=1, window_seconds=3600)
    assert not jobs.consume_limit("unit-test", identity, limit=1, window_seconds=3600)

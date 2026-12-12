from __future__ import annotations

import logging
import os
import threading
import time

from redis import Redis
from rq import Queue, Worker

from app.config import QUEUE_NAME, REDIS_URL
from app.services.storage import cleanup_expired_downloads

logger = logging.getLogger("vidown.worker")
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


def _cleanup_loop() -> None:
    """Prune expired media independently of new download submissions."""
    while True:
        try:
            removed = cleanup_expired_downloads()
            if removed:
                logger.info("Removed %s expired download directories", removed)
        except Exception:
            logger.exception("Periodic download cleanup failed")
        time.sleep(15 * 60)


def main() -> None:
    threading.Thread(target=_cleanup_loop, name="vidown-storage-cleanup", daemon=True).start()
    connection = Redis.from_url(REDIS_URL)
    queue = Queue(QUEUE_NAME, connection=connection)
    worker = Worker([queue], connection=connection, name=os.getenv("WORKER_NAME"))
    worker.work(with_scheduler=False, logging_level=os.getenv("LOG_LEVEL", "INFO"))


if __name__ == "__main__":
    main()

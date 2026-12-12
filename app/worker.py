from __future__ import annotations

import logging
import os

from redis import Redis
from rq import Queue, Worker

from app.config import QUEUE_NAME, REDIS_URL

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


def main() -> None:
    connection = Redis.from_url(REDIS_URL)
    queue = Queue(QUEUE_NAME, connection=connection)
    worker = Worker([queue], connection=connection, name=os.getenv("WORKER_NAME"))
    worker.work(with_scheduler=False, logging_level=os.getenv("LOG_LEVEL", "INFO"))


if __name__ == "__main__":
    main()

from __future__ import annotations

import shutil
import time

from app.config import DOWNLOAD_DIR, JOB_RETENTION_SECONDS


def cleanup_expired_downloads(now: float | None = None) -> int:
    """Delete job directories older than the configured retention window."""
    cutoff = (now if now is not None else time.time()) - JOB_RETENTION_SECONDS
    removed = 0
    for directory in DOWNLOAD_DIR.iterdir():
        try:
            if directory.is_dir() and directory.stat().st_mtime < cutoff:
                shutil.rmtree(directory)
                removed += 1
        except FileNotFoundError:
            continue
        except OSError:
            # A file may be in use during a deployment or a concurrent cleanup pass.
            continue
    return removed

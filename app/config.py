from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = Path(os.getenv("VIDOWN_DATA_DIR", str(BASE_DIR / "data"))).expanduser().resolve()
DOWNLOAD_DIR = DATA_DIR / "downloads"

REDIS_URL = os.getenv("VIDOWN_REDIS_URL", "redis://redis:6379/0")
QUEUE_NAME = os.getenv("VIDOWN_QUEUE_NAME", "vidown-downloads")
MAX_QUEUE_SIZE = max(1, int(os.getenv("VIDOWN_MAX_QUEUE_SIZE", "30")))
MAX_DOWNLOADS_PER_DAY = max(1, int(os.getenv("VIDOWN_MAX_DOWNLOADS_PER_DAY", "10")))
MAX_INSPECTIONS_PER_HOUR = max(1, int(os.getenv("VIDOWN_MAX_INSPECTIONS_PER_HOUR", "30")))
JOB_TIMEOUT_SECONDS = max(60, int(os.getenv("VIDOWN_JOB_TIMEOUT_SECONDS", "3600")))
JOB_RETENTION_SECONDS = max(3600, int(os.getenv("VIDOWN_JOB_RETENTION_SECONDS", "86400")))
MAX_CLIP_SECONDS = 60 * 60
MAX_SOURCE_DURATION_SECONDS = 2 * 60 * 60
MAX_FILESIZE_MB = max(100, int(os.getenv("VIDOWN_MAX_FILESIZE_MB", "2048")))
MAX_FILESIZE_BYTES = MAX_FILESIZE_MB * 1024 * 1024
MIN_FREE_SPACE_BYTES = (MAX_FILESIZE_BYTES * 2) + (512 * 1024 * 1024)

ALLOWED_DOMAINS = (
    "youtube.com",
    "youtu.be",
    "tiktok.com",
    "instagram.com",
)

SUPPORTED_QUALITIES = ("best", "2160p", "1440p", "1080p", "720p", "480p", "360p")
SUPPORTED_VIDEO_FORMATS = ("mp4", "mkv", "webm")
SUPPORTED_AUDIO_FORMATS = ("mp3", "m4a")
SUPPORTED_OUTPUT_FORMATS = SUPPORTED_VIDEO_FORMATS + SUPPORTED_AUDIO_FORMATS

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = Path(os.getenv("VIDOWN_DATA_DIR", str(BASE_DIR / "data"))).expanduser().resolve()
DOWNLOAD_DIR = DATA_DIR / "downloads"
MAX_ACTIVE_JOBS = max(1, int(os.getenv("VIDOWN_MAX_ACTIVE_JOBS", "2")))
JOB_RETENTION_SECONDS = 24 * 60 * 60
MAX_CLIP_SECONDS = 60 * 60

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

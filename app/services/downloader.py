from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yt_dlp

from app.config import DOWNLOAD_DIR, MAX_FILESIZE_BYTES, MAX_SOURCE_DURATION_SECONDS
from app.schemas import DownloadRequest
from app.services.extractor import extract_public_info
from app.services.formats import build_ydl_options
from app.services.registry import jobs
from app.services.url_guard import validate_source_url


def _progress_hook(job_id: str):
    def update_progress(data: dict[str, Any]) -> None:
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes") or 0
            progress = min(95, int(downloaded * 95 / total)) if total else 0
            jobs.update(
                job_id,
                status="downloading",
                progress=progress,
                speed=data.get("speed"),
                eta=data.get("eta"),
            )
        elif status == "finished":
            jobs.update(job_id, status="processing", progress=96, speed="", eta="")

    return update_progress


def run_download_job(job_id: str, request_data: dict[str, Any]) -> None:
    """RQ worker entry point. Files are stored on the persistent shared volume."""
    request = DownloadRequest.model_validate(request_data)
    job_dir = (DOWNLOAD_DIR / job_id).resolve()
    if job_dir.parent != DOWNLOAD_DIR.resolve():
        raise ValueError("Identificador de tarefa inválido.")
    job_dir.mkdir(parents=True, exist_ok=True)

    try:
        validate_source_url(request.url)
        info = extract_public_info(request.url)
        duration = info.get("duration")
        if duration and float(duration) > MAX_SOURCE_DURATION_SECONDS:
            raise ValueError("Este serviço aceita vídeos de até 2 horas.")
        if request.end_seconds is not None and duration and request.end_seconds > float(duration):
            raise ValueError("O fim do recorte ultrapassa a duração do vídeo.")

        jobs.update(job_id, title=request.title or str(info.get("title") or "Download"), status="downloading", progress=1)
        options = build_ydl_options(
            output_template=str(job_dir / "%(id)s.%(ext)s"),
            quality=request.quality,
            output_format=request.output_format,
            progress_hook=_progress_hook(job_id),
            start_seconds=request.start_seconds,
            end_seconds=request.end_seconds,
        )
        options["max_filesize"] = MAX_FILESIZE_BYTES
        options["noplaylist"] = True
        with yt_dlp.YoutubeDL(options) as downloader:
            downloader.extract_info(request.url, download=True)

        candidates = [
            path for path in job_dir.iterdir()
            if path.is_file() and not path.name.endswith((".part", ".ytdl"))
        ]
        if not candidates:
            raise RuntimeError("O processamento terminou, mas nenhum arquivo foi encontrado.")
        output = max(candidates, key=lambda path: path.stat().st_mtime)
        jobs.update(
            job_id,
            status="completed",
            progress=100,
            file_path=str(output),
            speed="",
            eta="",
            error="",
        )
    except Exception as exc:
        shutil.rmtree(job_dir, ignore_errors=True)
        jobs.update(
            job_id,
            status="failed",
            error=str(exc)[:500],
            progress=0,
            speed="",
            eta="",
        )
        raise

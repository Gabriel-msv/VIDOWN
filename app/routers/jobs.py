from __future__ import annotations

import mimetypes
import secrets
import shutil
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from app.config import (
    DOWNLOAD_DIR,
    JOB_RETENTION_SECONDS,
    MAX_DOWNLOADS_PER_DAY,
    MAX_QUEUE_SIZE,
)
from app.schemas import DownloadRequest
from app.services.registry import jobs

router = APIRouter(prefix="/api", tags=["downloads"])


def _client_identity(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _cleanup_expired_files() -> None:
    cutoff = time.time() - JOB_RETENTION_SECONDS
    for candidate in DOWNLOAD_DIR.iterdir():
        try:
            if candidate.is_dir() and candidate.stat().st_mtime < cutoff:
                shutil.rmtree(candidate, ignore_errors=True)
        except OSError:
            continue


def _public_job(job: dict) -> dict:
    return {
        "id": job["id"],
        "title": job["title"],
        "status": job["status"],
        "progress": job["progress"],
        "speed": job["speed"],
        "eta": job["eta"],
        "error": job["error"],
        "download_url": f"/api/jobs/{job['id']}/file" if job["status"] == "completed" else None,
    }


@router.post("/download", status_code=202)
def create_download(payload: DownloadRequest, request: Request) -> dict:
    _cleanup_expired_files()
    try:
        if jobs.active_count() >= MAX_QUEUE_SIZE:
            raise HTTPException(status_code=429, detail="A fila está cheia. Tente novamente em alguns minutos.")
        if not jobs.consume_limit("downloads", _client_identity(request), MAX_DOWNLOADS_PER_DAY, 86400):
            raise HTTPException(
                status_code=429,
                detail=f"Limite diário atingido ({MAX_DOWNLOADS_PER_DAY} downloads por endereço IP).",
            )
        job_id = secrets.token_urlsafe(18)
        jobs.enqueue(job_id, payload.title or "Seu vídeo está na fila", payload.model_dump())
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="A fila de downloads está temporariamente indisponível.") from exc
    return {"id": job_id, "status": "queued"}


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    try:
        job = jobs.get(job_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Não foi possível consultar a tarefa agora.") from exc
    if not job:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada ou expirada.")
    return _public_job(job)


@router.get("/jobs/{job_id}/file")
def download_file(job_id: str):
    try:
        job = jobs.get(job_id)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="O armazenamento está temporariamente indisponível.") from exc
    if not job or job["status"] != "completed" or not job["file_path"]:
        raise HTTPException(status_code=404, detail="O arquivo ainda não está disponível.")
    expected_dir = (DOWNLOAD_DIR / job_id).resolve()
    path = Path(job["file_path"]).resolve()
    if path.parent != expected_dir or not path.is_file():
        raise HTTPException(status_code=404, detail="O arquivo já foi removido ou expirou.")
    media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return FileResponse(path, filename=path.name, media_type=media_type)

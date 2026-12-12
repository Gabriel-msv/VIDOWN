from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app.config import MAX_ACTIVE_JOBS
from app.schemas import DownloadRequest
from app.services.downloader import run_download_job
from app.services.registry import jobs

router = APIRouter(prefix="/api", tags=["downloads"])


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
def create_download(payload: DownloadRequest, background_tasks: BackgroundTasks) -> dict:
    if jobs.active_count() >= MAX_ACTIVE_JOBS:
        raise HTTPException(status_code=429, detail="A fila local já atingiu o limite de downloads ativos.")
    job_id = secrets.token_urlsafe(12)
    jobs.create(job_id, payload.title or "Download em preparação")
    background_tasks.add_task(run_download_job, job_id, payload.model_dump())
    return {"id": job_id, "status": "queued"}


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
    return _public_job(job)


@router.get("/jobs/{job_id}/file")
def download_file(job_id: str):
    job = jobs.get(job_id)
    if not job or job["status"] != "completed" or not job["file_path"]:
        raise HTTPException(status_code=404, detail="O arquivo ainda não está disponível.")
    path = Path(job["file_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="O arquivo já foi removido.")
    return FileResponse(
        path,
        filename=path.name,
        media_type="application/octet-stream",
        background=BackgroundTask(path.unlink, missing_ok=True),
    )

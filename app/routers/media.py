from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.config import MAX_INSPECTIONS_PER_HOUR
from app.schemas import InspectRequest
from app.services.extractor import MediaExtractionError, extract_public_info, public_metadata
from app.services.registry import jobs
from app.services.url_guard import UnsupportedSourceError

router = APIRouter(prefix="/api", tags=["media"])


@router.post("/inspect")
def inspect_media(payload: InspectRequest, request: Request) -> dict:
    identity = request.client.host if request.client else "unknown"
    try:
        if not jobs.consume_limit("inspect", identity, MAX_INSPECTIONS_PER_HOUR, 3600):
            raise HTTPException(status_code=429, detail="Muitas análises em sequência. Aguarde um pouco.")
        info = extract_public_info(payload.url)
    except HTTPException:
        raise
    except (UnsupportedSourceError, MediaExtractionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="O serviço de análise está temporariamente indisponível.") from exc
    return public_metadata(info)

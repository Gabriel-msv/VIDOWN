from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas import InspectRequest
from app.services.extractor import MediaExtractionError, extract_public_info, public_metadata
from app.services.url_guard import UnsupportedSourceError

router = APIRouter(prefix="/api", tags=["media"])


@router.post("/inspect")
def inspect_media(payload: InspectRequest) -> dict:
    try:
        info = extract_public_info(payload.url)
    except (UnsupportedSourceError, MediaExtractionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return public_metadata(info)

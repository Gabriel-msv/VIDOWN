from __future__ import annotations

from typing import Any

import yt_dlp

from app.services.url_guard import validate_source_url


class MediaExtractionError(RuntimeError):
    """Raised when a platform does not provide accessible video metadata."""


def extract_public_info(url: str) -> dict[str, Any]:
    safe_url = validate_source_url(url)
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "retries": 1,
        "extractor_retries": 1,
    }
    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            info = downloader.extract_info(safe_url, download=False)
    except Exception as exc:  # yt-dlp exposes platform-specific exception types
        raise MediaExtractionError(
            "Não foi possível analisar este link. Verifique se o vídeo é público e tente novamente."
        ) from exc

    if not isinstance(info, dict):
        raise MediaExtractionError("A plataforma não retornou informações do vídeo.")
    if info.get("_type") in {"playlist", "multi_video"}:
        raise MediaExtractionError("Por segurança, selecione um vídeo individual, não uma playlist.")
    return info


def public_metadata(info: dict[str, Any]) -> dict[str, Any]:
    formats = info.get("formats") or []
    heights = [item.get("height") for item in formats if item.get("height")]
    max_height = max(heights, default=None)
    qualities = ["best"]
    for height in (2160, 1440, 1080, 720, 480, 360):
        if max_height and max_height >= height:
            qualities.append(f"{height}p")

    return {
        "id": str(info.get("id") or ""),
        "title": str(info.get("title") or "Vídeo sem título"),
        "thumbnail": info.get("thumbnail"),
        "duration": info.get("duration"),
        "uploader": info.get("uploader") or info.get("channel") or "",
        "platform": info.get("extractor_key") or info.get("extractor") or "Mídia",
        "qualities": qualities,
    }
}

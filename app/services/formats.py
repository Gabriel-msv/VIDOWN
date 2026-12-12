from __future__ import annotations

from typing import Any


def quality_selector(quality: str, output_format: str) -> str:
    if output_format in {"mp3", "m4a"}:
        if output_format == "m4a":
            return "bestaudio[ext=m4a]/bestaudio"
        return "bestaudio/best"

    if quality == "best":
        return "bestvideo*+bestaudio/best"

    height = int(quality.removesuffix("p"))
    return f"bestvideo*[height<={height}]+bestaudio/best[height<={height}]/best"


def build_ydl_options(
    *,
    output_template: str,
    quality: str,
    output_format: str,
    progress_hook: Any,
    start_seconds: float | None = None,
    end_seconds: float | None = None,
) -> dict[str, Any]:
    options: dict[str, Any] = {
        "format": quality_selector(quality, output_format),
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 2,
        "fragment_retries": 2,
        "progress_hooks": [progress_hook],
        "overwrites": True,
    }

    if output_format in {"mp4", "mkv", "webm"}:
        options["merge_output_format"] = output_format
        options["postprocessors"] = [
            {"key": "FFmpegVideoConvertor", "preferedformat": output_format}
        ]
    elif output_format == "mp3":
        options["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ]
    elif output_format == "m4a":
        options["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "m4a",
                "preferredquality": "192",
            }
        ]

    if start_seconds is not None and end_seconds is not None:
        from yt_dlp.utils import download_range_func

        options["download_ranges"] = download_range_func(None, [(start_seconds, end_seconds)])
        options["force_keyframes_at_cuts"] = True

    return options

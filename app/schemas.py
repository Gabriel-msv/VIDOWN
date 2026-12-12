from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

Quality = Literal["best", "2160p", "1440p", "1080p", "720p", "480p", "360p"]
OutputFormat = Literal["mp4", "mkv", "webm", "mp3", "m4a"]


class InspectRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)


class DownloadRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    title: str | None = Field(default=None, max_length=240)
    quality: Quality = "best"
    output_format: OutputFormat = "mp4"
    start_seconds: float | None = Field(default=None, ge=0)
    end_seconds: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_clip_range(self) -> "DownloadRequest":
        start, end = self.start_seconds, self.end_seconds
        if (start is None) != (end is None):
            raise ValueError("Informe início e fim do recorte, ou deixe os dois vazios.")
        if start is not None and end is not None:
            if end <= start:
                raise ValueError("O fim do recorte precisa ser maior que o início.")
            if end - start > 3600:
                raise ValueError("O recorte não pode ultrapassar 60 minutos.")
        return self

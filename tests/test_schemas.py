import pytest
from pydantic import ValidationError

from app.schemas import DownloadRequest


def test_download_request_accepts_complete_clip_range():
    request = DownloadRequest(
        url="https://youtu.be/abc123",
        quality="720p",
        output_format="mp4",
        start_seconds=5,
        end_seconds=18,
    )
    assert request.end_seconds - request.start_seconds == 13


def test_download_request_rejects_one_sided_clip():
    with pytest.raises(ValidationError):
        DownloadRequest(url="https://youtu.be/abc123", start_seconds=4)


def test_download_request_rejects_reversed_clip():
    with pytest.raises(ValidationError):
        DownloadRequest(url="https://youtu.be/abc123", start_seconds=10, end_seconds=4)


def test_download_request_rejects_clip_over_one_hour():
    with pytest.raises(ValidationError):
        DownloadRequest(url="https://youtu.be/abc123", start_seconds=0, end_seconds=3601)

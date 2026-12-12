import pytest

from app.services.url_guard import UnsupportedSourceError, validate_source_url


@pytest.mark.parametrize(
    "url",
    [
        "https://youtube.com/watch?v=abc123",
        "https://youtu.be/abc123",
        "https://www.tiktok.com/@creator/video/123",
        "https://www.instagram.com/reel/abc123/",
    ],
)
def test_accepts_supported_platforms(url):
    assert validate_source_url(url) == url


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "http://127.0.0.1/video",
        "http://localhost/video",
        "https://example.com/video",
        "https://youtube.com.evil.test/watch?v=abc",
        "https://user:pass@youtube.com/watch?v=abc",
        "https://youtube.com:8443/watch?v=abc",
    ],
)
def test_rejects_unsupported_or_malformed_urls(url):
    with pytest.raises(UnsupportedSourceError):
        validate_source_url(url)

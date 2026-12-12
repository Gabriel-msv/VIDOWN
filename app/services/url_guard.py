from __future__ import annotations

import ipaddress
from urllib.parse import urlsplit

from app.config import ALLOWED_DOMAINS


class UnsupportedSourceError(ValueError):
    """Raised when a URL is not from a supported public platform."""


def validate_source_url(url: str) -> str:
    """Validate the URL shape and restrict it to supported platform domains."""
    try:
        parsed = urlsplit(url.strip())
        host = (parsed.hostname or "").rstrip(".").lower()
        port = parsed.port
    except ValueError as exc:
        raise UnsupportedSourceError("URL inválida.") from exc

    if parsed.scheme not in {"http", "https"}:
        raise UnsupportedSourceError("Use um link HTTP ou HTTPS.")
    if not host or parsed.username or parsed.password:
        raise UnsupportedSourceError("O link informado não é válido.")
    if port not in {None, 80, 443}:
        raise UnsupportedSourceError("Portas personalizadas não são aceitas.")

    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise UnsupportedSourceError("Links por endereço IP não são aceitos.")

    if not any(host == domain or host.endswith(f".{domain}") for domain in ALLOWED_DOMAINS):
        raise UnsupportedSourceError("Use um link do YouTube, TikTok ou Instagram.")

    return url.strip()

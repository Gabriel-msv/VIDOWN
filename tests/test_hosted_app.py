from app.main import app


def test_public_site_and_api_routes_are_registered():
    routes = {route.path for route in app.routes}
    assert "/" in routes
    assert "/terms" in routes
    assert "/privacy" in routes
    assert "/api/health" in routes
    assert "/api/inspect" in routes
    assert "/api/download" in routes
    assert "/api/jobs/{job_id}" in routes
    assert "/api/jobs/{job_id}/file" in routes


def test_worker_and_downloader_modules_import():
    import app.services.downloader  # noqa: F401
    import app.worker  # noqa: F401

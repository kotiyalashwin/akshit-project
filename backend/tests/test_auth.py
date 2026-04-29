import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _stub_google_creds(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "fake-client-id")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "fake-client-secret")
    monkeypatch.setenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
    from app.core.config import get_settings

    get_settings.cache_clear()


def test_build_flow_uses_expected_scopes():
    from app.services.google_auth import SCOPES, build_flow

    flow = build_flow()
    assert set(flow.oauth2session.scope) == set(SCOPES)
    assert flow.redirect_uri == "http://localhost:8000/auth/google/callback"


def test_login_redirects_to_google():
    from app.main import app

    client = TestClient(app, follow_redirects=False)
    r = client.get("/auth/google/login")
    assert r.status_code in (302, 307)
    location = r.headers["location"]
    assert location.startswith("https://accounts.google.com/")

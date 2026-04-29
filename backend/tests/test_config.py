import pytest


@pytest.fixture
def env_vars(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-client-id")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "test-client-secret")
    monkeypatch.setenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.0-flash")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./data/test.db")
    monkeypatch.setenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
    monkeypatch.setenv("BACKEND_HOST", "127.0.0.1")
    monkeypatch.setenv("BACKEND_PORT", "8000")


def test_settings_loads_from_env(env_vars):
    from app.core.config import Settings

    settings = Settings(_env_file=None)
    assert settings.google_client_id == "test-client-id"
    assert settings.google_client_secret == "test-client-secret"
    assert settings.google_redirect_uri == "http://localhost:8000/auth/google/callback"
    assert settings.gemini_api_key == "test-gemini-key"
    assert settings.gemini_model == "gemini-2.0-flash"
    assert settings.database_url == "sqlite:///./data/test.db"
    assert settings.cors_origins == ["http://localhost:5173", "http://localhost:3000"]
    assert settings.backend_host == "127.0.0.1"
    assert settings.backend_port == 8000


def test_get_settings_is_cached(env_vars):
    from app.core.config import get_settings

    get_settings.cache_clear()
    a = get_settings()
    b = get_settings()
    assert a is b

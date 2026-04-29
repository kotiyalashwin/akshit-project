"""Test fixtures: isolated SQLite DB + isolated data dir per test."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def isolated_app(tmp_path, monkeypatch):
    """Returns a TestClient with the FastAPI app rebuilt against an isolated DB and data dir."""
    from fastapi.testclient import TestClient

    from app.core.config import get_settings

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    get_settings.cache_clear()

    # Rebuild the engine pointed at the temp DB.
    from app.db import session as db_session

    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    monkeypatch.setattr(db_session, "engine", engine)
    monkeypatch.setattr(db_session, "SessionLocal", SessionLocal)

    # Re-point data-dir-derived helpers at tmp_path.
    from app.db import init_db as init_db_mod
    from app.services import google_auth, jobs as jobs_mod, resumes as resumes_mod

    monkeypatch.setattr(init_db_mod, "_data_root", lambda: tmp_path)
    monkeypatch.setattr(resumes_mod, "_resumes_dir", lambda: tmp_path / "resumes")
    monkeypatch.setattr(jobs_mod, "_uploads_dir", lambda: tmp_path / "uploads")
    monkeypatch.setattr(google_auth, "_token_path", lambda: tmp_path / "token.json")

    # By default, neuter the BackgroundTasks-fired worker so tests that hit POST /jobs
    # don't accidentally call Gemini. Tests that want the worker to actually do work
    # should re-patch `app.api.jobs.run_job`.
    from app.api import jobs as jobs_api

    monkeypatch.setattr(jobs_api, "run_job", lambda _job_id: None)

    # Force-create tables now (lifespan only runs on TestClient startup, but the override above
    # changed engine after import-time wiring).
    from app.db.base import Base
    from app.db import models  # noqa: F401

    (tmp_path / "resumes").mkdir(parents=True, exist_ok=True)
    (tmp_path / "uploads").mkdir(parents=True, exist_ok=True)
    (tmp_path / "outputs").mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)

    from app.main import app

    with TestClient(app) as client:
        yield client, tmp_path

"""Background worker that drives the per-row LangGraph pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from app.agent.state import AgentState
from app.db import session as db_session
from app.db.models import Job, JobRow


def _outputs_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "outputs"


def _default_runner(state: AgentState, *, creds) -> AgentState:
    """Production runner: builds the real graph with real clients + Gemini."""
    from app.agent.graph import run_for_row
    from app.agent.llm import get_llm
    from app.clients.gmail import save_draft
    from app.clients.google_drive import fetch_jd_text

    return run_for_row(
        state,
        llm=get_llm(),
        creds=creds,
        drive_fetcher=fetch_jd_text,
        gmail_saver=save_draft,
    )


def _default_creds_loader():
    from app.services.google_auth import load_credentials

    return load_credentials()


def run_job(
    job_id: int,
    *,
    runner: Optional[Callable[..., AgentState]] = None,
    creds_loader: Optional[Callable[[], object]] = None,
) -> None:
    """Execute every row in `job_id`. Each row is independent — exceptions in one
    don't kill the rest. The job-level status flips to running on entry, done on
    exit (regardless of per-row failures)."""

    runner = runner or _default_runner
    creds_loader = creds_loader or _default_creds_loader

    creds = creds_loader()

    with db_session.SessionLocal() as db:
        job = db.get(Job, job_id)
        if job is None:
            return

        job.status = "running"
        db.commit()

        for row in list(job.rows):
            _run_one_row(db, job, row, creds=creds, runner=runner)

        job.status = "done"
        job.finished_at = datetime.now(timezone.utc)
        db.commit()


def _run_one_row(db, job: Job, row: JobRow, *, creds, runner) -> None:
    row.status = "running"
    row.error = None
    db.commit()

    state: AgentState = {
        "company_name": row.company_name,
        "jd_drive_link": row.jd_drive_link,
        "recipient_emails": list(row.recipient_emails or []),
        "base_resume_text": job.base_resume.extracted_text or "",
    }

    try:
        final = runner(state, creds=creds)
    except Exception as e:  # defense-in-depth: graph itself blew up
        row.status = "failed"
        row.error = f"runner crashed: {e}"
        db.commit()
        return

    if final.get("error"):
        row.status = "failed"
        row.error = final["error"]
        # Persist any partial outputs we did get.
        row.jd_text = final.get("jd_text") or row.jd_text
        row.tailored_resume_md = final.get("tailored_resume_md") or row.tailored_resume_md
        db.commit()
        return

    row.jd_text = final.get("jd_text")
    row.tailored_resume_md = final.get("tailored_resume_md")
    row.email_subject = final.get("email_subject")
    row.email_body = final.get("email_body")
    row.gmail_draft_id = final.get("gmail_draft_id")

    md_path = _persist_resume_md(job_id=job.id, row_id=row.id, md=final.get("tailored_resume_md", ""))
    row.resume_md_path = str(md_path) if md_path else None
    row.status = "done"
    db.commit()


def _persist_resume_md(*, job_id: int, row_id: int, md: str) -> Optional[Path]:
    if not md:
        return None
    out_dir = _outputs_dir() / str(job_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{row_id}.md"
    path.write_text(md, encoding="utf-8")
    return path

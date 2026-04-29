from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import BaseResume, Job, JobRow
from app.services.excel import parse_companies


def _uploads_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "uploads"


def create_job(db: Session, *, base_resume_id: int, excel_filename: str, excel_file: BinaryIO) -> Job:
    resume = db.get(BaseResume, base_resume_id)
    if resume is None:
        raise ValueError(f"base resume {base_resume_id} not found")

    target_dir = _uploads_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(excel_filename).suffix.lower() or ".xlsx"
    stored = target_dir / f"{uuid.uuid4().hex}{suffix}"
    with stored.open("wb") as out:
        shutil.copyfileobj(excel_file, out)

    parsed = parse_companies(stored)

    job = Job(excel_path=str(stored), base_resume_id=resume.id, status="queued")
    db.add(job)
    db.flush()

    for entry in parsed:
        db.add(
            JobRow(
                job_id=job.id,
                company_name=entry["company_name"],
                jd_drive_link=entry["jd_drive_link"],
                recipient_emails=entry["recipient_emails"],
                status="queued",
            )
        )

    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session) -> list[Job]:
    return list(
        db.execute(select(Job).order_by(Job.created_at.desc(), Job.id.desc())).scalars()
    )


def get_job(db: Session, job_id: int) -> Job | None:
    return db.get(Job, job_id)

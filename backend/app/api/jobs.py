from pathlib import Path

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db.models import JobRow
from app.db.session import get_db
from app.services import render
from app.services.excel import InvalidExcel
from app.services.jobs import create_job, get_job, list_jobs
from app.services.worker import _outputs_dir, run_job

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _row_summary(rows) -> dict:
    counts = {"queued": 0, "running": 0, "done": 0, "failed": 0}
    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
    return counts


def _serialize_job_summary(job) -> dict:
    return {
        "id": job.id,
        "status": job.status,
        "row_counts": _row_summary(job.rows),
        "row_count": len(job.rows),
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "finished_at": job.finished_at.isoformat() if job.finished_at else None,
        "base_resume_id": job.base_resume_id,
    }


def _serialize_row(row) -> dict:
    return {
        "id": row.id,
        "company_name": row.company_name,
        "jd_drive_link": row.jd_drive_link,
        "recipient_emails": row.recipient_emails,
        "status": row.status,
        "error": row.error,
        "email_subject": row.email_subject,
        "gmail_draft_id": row.gmail_draft_id,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _serialize_job_detail(job) -> dict:
    base = _serialize_job_summary(job)
    base["rows"] = [_serialize_row(r) for r in job.rows]
    return base


@router.post("", status_code=200)
def create_job_endpoint(
    background_tasks: BackgroundTasks,
    excel_file: UploadFile = File(...),
    base_resume_id: int = Form(...),
    db: Session = Depends(get_db),
) -> dict:
    if not excel_file.filename:
        raise HTTPException(status_code=400, detail="excel filename required")
    try:
        job = create_job(
            db,
            base_resume_id=base_resume_id,
            excel_filename=excel_file.filename,
            excel_file=excel_file.file,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except InvalidExcel as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    background_tasks.add_task(run_job, job.id)
    return {"job_id": job.id, "row_count": len(job.rows)}


@router.get("")
def list_jobs_endpoint(db: Session = Depends(get_db)) -> list[dict]:
    return [_serialize_job_summary(j) for j in list_jobs(db)]


@router.get("/{job_id}")
def get_job_endpoint(job_id: int, db: Session = Depends(get_db)) -> dict:
    job = get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return _serialize_job_detail(job)


def _load_row(db: Session, job_id: int, row_id: int) -> JobRow:
    row = db.get(JobRow, row_id)
    if row is None or row.job_id != job_id:
        raise HTTPException(status_code=404, detail="row not found")
    return row


@router.get("/{job_id}/rows/{row_id}/resume")
def download_resume(
    job_id: int,
    row_id: int,
    format: str = Query("md", pattern="^(md|pdf|docx)$"),
    db: Session = Depends(get_db),
):
    row = _load_row(db, job_id, row_id)
    if not row.tailored_resume_md:
        raise HTTPException(status_code=404, detail="resume not generated yet")

    if format == "md":
        return Response(
            content=row.tailored_resume_md,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f'attachment; filename="resume-{row.company_name}.md"'
            },
        )

    if format == "pdf":
        cached = _cached_export(job_id, row.id, ".pdf")
        if not cached.exists():
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_bytes(render.markdown_to_pdf(row.tailored_resume_md))
        return Response(
            content=cached.read_bytes(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="resume-{row.company_name}.pdf"'
            },
        )

    if format == "docx":
        cached = _cached_export(job_id, row.id, ".docx")
        if not cached.exists():
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_bytes(render.markdown_to_docx(row.tailored_resume_md))
        return Response(
            content=cached.read_bytes(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f'attachment; filename="resume-{row.company_name}.docx"'
            },
        )

    raise HTTPException(status_code=400, detail=f"unknown format: {format}")


def _cached_export(job_id: int, row_id: int, suffix: str) -> Path:
    return _outputs_dir() / str(job_id) / f"{row_id}{suffix}"


@router.get("/{job_id}/rows/{row_id}/email")
def get_email_preview(
    job_id: int, row_id: int, db: Session = Depends(get_db)
) -> dict:
    row = _load_row(db, job_id, row_id)
    if not row.email_subject and not row.email_body and not row.gmail_draft_id:
        raise HTTPException(status_code=404, detail="email not generated yet")
    draft_url = (
        f"https://mail.google.com/mail/u/0/#drafts/{row.gmail_draft_id}"
        if row.gmail_draft_id
        else None
    )
    return {
        "subject": row.email_subject,
        "body": row.email_body,
        "gmail_draft_id": row.gmail_draft_id,
        "gmail_draft_url": draft_url,
    }

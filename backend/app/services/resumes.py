from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import BinaryIO

from sqlalchemy.orm import Session

from app.db.models import BaseResume
from app.services.resume_text import UnsupportedResumeFormat, extract_text

ALLOWED_EXT = {".pdf", ".docx"}
MAX_BYTES = 5 * 1024 * 1024


class ResumeTooLarge(ValueError):
    pass


def _resumes_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "resumes"


def store_upload(db: Session, *, filename: str, fileobj: BinaryIO) -> BaseResume:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXT:
        raise UnsupportedResumeFormat(f"unsupported extension: {suffix}")

    target_dir = _resumes_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    stored = target_dir / f"{uuid.uuid4().hex}{suffix}"

    with stored.open("wb") as out:
        size = 0
        while True:
            chunk = fileobj.read(64 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_BYTES:
                out.close()
                stored.unlink(missing_ok=True)
                raise ResumeTooLarge("resume exceeds 5 MB limit")
            out.write(chunk)

    text = extract_text(stored)

    row = BaseResume(filename=filename, stored_path=str(stored), extracted_text=text)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def delete_resume(db: Session, resume_id: int) -> bool:
    row = db.get(BaseResume, resume_id)
    if row is None:
        return False
    try:
        Path(row.stored_path).unlink(missing_ok=True)
    except OSError:
        pass
    db.delete(row)
    db.commit()
    return True


def list_resumes(db: Session) -> list[BaseResume]:
    from sqlalchemy import select

    return list(
        db.execute(
            select(BaseResume).order_by(
                BaseResume.uploaded_at.desc(), BaseResume.id.desc()
            )
        ).scalars()
    )

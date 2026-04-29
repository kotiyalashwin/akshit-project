from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db.models import BaseResume
from app.db.session import get_db
from app.services.resume_text import UnsupportedResumeFormat
from app.services.resumes import (
    ResumeTooLarge,
    delete_resume,
    list_resumes,
    store_upload,
)

router = APIRouter(prefix="/resumes", tags=["resumes"])


def _serialize(r: BaseResume, *, include_preview: bool = True) -> dict:
    data = {
        "id": r.id,
        "filename": r.filename,
        "uploaded_at": r.uploaded_at.isoformat() if r.uploaded_at else None,
    }
    if include_preview:
        data["extracted_text_preview"] = (r.extracted_text or "")[:500]
    return data


@router.post("", status_code=200)
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="filename required")
    try:
        row = store_upload(db, filename=file.filename, fileobj=file.file)
    except UnsupportedResumeFormat as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except ResumeTooLarge as e:
        raise HTTPException(status_code=413, detail=str(e)) from e
    return _serialize(row)


@router.get("")
def list_resumes_endpoint(db: Session = Depends(get_db)) -> list[dict]:
    return [_serialize(r, include_preview=False) for r in list_resumes(db)]


@router.get("/{resume_id}")
def get_resume(resume_id: int, db: Session = Depends(get_db)) -> dict:
    row = db.get(BaseResume, resume_id)
    if row is None:
        raise HTTPException(status_code=404, detail="resume not found")
    return _serialize(row)


@router.delete("/{resume_id}", status_code=204)
def delete_resume_endpoint(resume_id: int, db: Session = Depends(get_db)) -> Response:
    ok = delete_resume(db, resume_id)
    if not ok:
        raise HTTPException(status_code=404, detail="resume not found")
    return Response(status_code=204)

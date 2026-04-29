from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.models import BaseResume, Job, JobRow, User


def _make_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    return Session()


def test_create_user_and_resume():
    s = _make_session()
    u = User(google_email="me@example.com")
    r = BaseResume(filename="r.pdf", stored_path="/tmp/r.pdf", extracted_text="Hello")
    s.add_all([u, r])
    s.commit()
    assert u.id == 1
    assert r.id == 1


def test_job_with_rows_relationship():
    s = _make_session()
    r = BaseResume(filename="r.pdf", stored_path="/tmp/r.pdf", extracted_text="Hello")
    s.add(r)
    s.commit()

    job = Job(excel_path="/tmp/x.xlsx", base_resume_id=r.id, status="queued")
    s.add(job)
    s.commit()

    row1 = JobRow(
        job_id=job.id,
        company_name="Acme",
        jd_drive_link="https://drive.google.com/file/d/abc/view",
        recipient_emails=["hr@acme.com"],
        status="queued",
    )
    row2 = JobRow(
        job_id=job.id,
        company_name="Beta",
        jd_drive_link="https://drive.google.com/file/d/def/view",
        recipient_emails=[],
        status="queued",
    )
    s.add_all([row1, row2])
    s.commit()

    s.refresh(job)
    assert len(job.rows) == 2
    assert job.base_resume.filename == "r.pdf"
    assert row1.job is job
    assert row1.recipient_emails == ["hr@acme.com"]

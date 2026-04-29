from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

JOB_STATUSES = ("queued", "running", "done", "failed")
ROW_STATUSES = ("queued", "running", "done", "failed")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    google_email: Mapped[str] = mapped_column(String(320), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class BaseResume(Base):
    __tablename__ = "base_resumes"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    stored_path: Mapped[str] = mapped_column(String(512))
    extracted_text: Mapped[str] = mapped_column(Text)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    jobs: Mapped[list["Job"]] = relationship(back_populates="base_resume")


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    excel_path: Mapped[str] = mapped_column(String(512))
    base_resume_id: Mapped[int] = mapped_column(ForeignKey("base_resumes.id"))
    status: Mapped[str] = mapped_column(String(16), default="queued")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    base_resume: Mapped[BaseResume] = relationship(back_populates="jobs")
    rows: Mapped[list["JobRow"]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobRow.id",
    )


class JobRow(Base):
    __tablename__ = "job_rows"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"))
    company_name: Mapped[str] = mapped_column(String(255))
    jd_drive_link: Mapped[str] = mapped_column(String(1024))
    recipient_emails: Mapped[list[str]] = mapped_column(JSON, default=list)

    jd_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tailored_resume_md: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resume_md_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    email_subject: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    email_body: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    gmail_draft_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    status: Mapped[str] = mapped_column(String(16), default="queued")
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    job: Mapped[Job] = relationship(back_populates="rows")

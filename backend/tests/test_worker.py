from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def _setup_job(client) -> int:
    with (FIXTURES / "sample_resume.pdf").open("rb") as f:
        rid = client.post("/resumes", files={"file": ("r.pdf", f, "application/pdf")}).json()["id"]
    with (FIXTURES / "companies_sample.xlsx").open("rb") as f:
        return client.post(
            "/jobs",
            data={"base_resume_id": str(rid)},
            files={
                "excel_file": (
                    "companies_sample.xlsx",
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        ).json()["job_id"]


def test_run_job_marks_rows_done_and_writes_md(isolated_app, monkeypatch):
    client, tmp_path = isolated_app
    job_id = _setup_job(client)

    from app.services import worker

    monkeypatch.setattr(worker, "_outputs_dir", lambda: tmp_path / "outputs")

    def fake_runner(state, *, creds):
        return {
            **state,
            "jd_text": f"JD for {state['company_name']}",
            "tailored_resume_md": f"# Resume for {state['company_name']}\n",
            "email_subject": f"Hi {state['company_name']}",
            "email_body": "Body",
            "gmail_draft_id": f"draft-{state['company_name']}",
        }

    worker.run_job(job_id, runner=fake_runner, creds_loader=lambda: None)

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "done"
    assert all(r["status"] == "done" for r in detail["rows"])

    md_dir = tmp_path / "outputs" / str(job_id)
    assert md_dir.is_dir()
    md_files = sorted(md_dir.glob("*.md"))
    assert len(md_files) == 3
    assert "Resume for Acme Corp" in md_files[0].read_text()


def test_create_job_endpoint_runs_worker(isolated_app, monkeypatch):
    client, tmp_path = isolated_app

    from app.services import worker

    monkeypatch.setattr(worker, "_outputs_dir", lambda: tmp_path / "outputs")

    def fake_runner(state, *, creds):
        return {
            **state,
            "jd_text": "x",
            "tailored_resume_md": "# r",
            "email_subject": "s",
            "email_body": "b",
            "gmail_draft_id": "d",
        }

    real_run_job = worker.run_job

    def patched_run_job(job_id):
        real_run_job(job_id, runner=fake_runner, creds_loader=lambda: None)

    # The endpoint imports run_job from worker; replace at module level on the api.
    from app.api import jobs as jobs_api

    monkeypatch.setattr(jobs_api, "run_job", patched_run_job)

    job_id = _setup_job(client)

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "done"
    assert all(r["status"] == "done" for r in detail["rows"])


def test_run_job_marks_row_failed_on_error(isolated_app, monkeypatch):
    client, tmp_path = isolated_app
    job_id = _setup_job(client)

    from app.services import worker

    monkeypatch.setattr(worker, "_outputs_dir", lambda: tmp_path / "outputs")

    def runner(state, *, creds):
        if state["company_name"] == "Beta Inc":
            return {**state, "error": "drive blew up"}
        return {
            **state,
            "jd_text": "ok",
            "tailored_resume_md": "# r",
            "email_subject": "s",
            "email_body": "b",
            "gmail_draft_id": "d",
        }

    worker.run_job(job_id, runner=runner, creds_loader=lambda: None)

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "done"
    statuses = {r["company_name"]: r["status"] for r in detail["rows"]}
    assert statuses["Acme Corp"] == "done"
    assert statuses["Beta Inc"] == "failed"
    assert statuses["Gamma LLC"] == "done"
    beta = next(r for r in detail["rows"] if r["company_name"] == "Beta Inc")
    assert beta["error"] == "drive blew up"

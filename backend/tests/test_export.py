from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def _run_job_and_get_detail(client, tmp_path, monkeypatch):
    """Helper: submit a job with a stub runner and return the job detail."""
    from app.api import jobs as jobs_api
    from app.services import worker

    monkeypatch.setattr(worker, "_outputs_dir", lambda: tmp_path / "outputs")

    def fake_runner(state, *, creds):
        return {
            **state,
            "jd_text": "JD",
            "tailored_resume_md": f"# Resume for {state['company_name']}\n\nBody.",
            "email_subject": f"Applying to {state['company_name']}",
            "email_body": "Hi there",
            "gmail_draft_id": f"draft-{state['company_name']}",
        }

    real = worker.run_job

    def patched(job_id):
        real(job_id, runner=fake_runner, creds_loader=lambda: None)

    monkeypatch.setattr(jobs_api, "run_job", patched)

    with (FIXTURES / "sample_resume.pdf").open("rb") as f:
        rid = client.post("/resumes", files={"file": ("r.pdf", f, "application/pdf")}).json()["id"]
    with (FIXTURES / "companies_sample.xlsx").open("rb") as f:
        job_id = client.post(
            "/jobs",
            data={"base_resume_id": str(rid)},
            files={
                "excel_file": (
                    "x.xlsx",
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        ).json()["job_id"]
    return job_id, client.get(f"/jobs/{job_id}").json()


def test_download_md(isolated_app, monkeypatch):
    client, tmp_path = isolated_app
    job_id, detail = _run_job_and_get_detail(client, tmp_path, monkeypatch)
    row = detail["rows"][0]
    r = client.get(f"/jobs/{job_id}/rows/{row['id']}/resume?format=md")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/markdown")
    assert "Resume for Acme Corp" in r.text


def test_download_pdf_caches_to_disk(isolated_app, monkeypatch):
    client, tmp_path = isolated_app

    # Patch the export-cache dir helper used by the endpoint to point at tmp_path/outputs.
    from app.api import jobs as jobs_api

    monkeypatch.setattr(jobs_api, "_outputs_dir", lambda: tmp_path / "outputs")

    job_id, detail = _run_job_and_get_detail(client, tmp_path, monkeypatch)
    row = detail["rows"][0]
    r = client.get(f"/jobs/{job_id}/rows/{row['id']}/resume?format=pdf")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.content[:4] == b"%PDF"

    cached = tmp_path / "outputs" / str(job_id) / f"{row['id']}.pdf"
    assert cached.exists()
    assert cached.stat().st_size == len(r.content)


def test_render_smoke():
    from app.services.render import markdown_to_pdf

    out = markdown_to_pdf("# Hello\n\nWorld.\n\n- a\n- b")
    assert out[:4] == b"%PDF"
    assert len(out) > 200


def test_download_docx_caches_to_disk(isolated_app, monkeypatch):
    import io

    client, tmp_path = isolated_app

    from app.api import jobs as jobs_api

    monkeypatch.setattr(jobs_api, "_outputs_dir", lambda: tmp_path / "outputs")

    job_id, detail = _run_job_and_get_detail(client, tmp_path, monkeypatch)
    row = detail["rows"][0]
    r = client.get(f"/jobs/{job_id}/rows/{row['id']}/resume?format=docx")
    assert r.status_code == 200
    assert "wordprocessingml" in r.headers["content-type"]

    from docx import Document

    doc = Document(io.BytesIO(r.content))
    assert len(doc.paragraphs) >= 1
    cached = tmp_path / "outputs" / str(job_id) / f"{row['id']}.docx"
    assert cached.exists()


def test_email_preview_endpoint(isolated_app, monkeypatch):
    client, tmp_path = isolated_app
    job_id, detail = _run_job_and_get_detail(client, tmp_path, monkeypatch)
    row = detail["rows"][0]
    r = client.get(f"/jobs/{job_id}/rows/{row['id']}/email")
    assert r.status_code == 200
    body = r.json()
    assert body["subject"] == "Applying to Acme Corp"
    assert body["body"] == "Hi there"
    assert body["gmail_draft_id"] == "draft-Acme Corp"
    assert body["gmail_draft_url"].endswith("draft-Acme Corp")


def test_render_docx_smoke():
    import io

    from docx import Document

    from app.services.render import markdown_to_docx

    raw = markdown_to_docx("# Title\n\nA paragraph.\n\n- item one\n- item two")
    doc = Document(io.BytesIO(raw))
    texts = [p.text for p in doc.paragraphs]
    assert "Title" in texts
    assert any("item one" in t for t in texts)

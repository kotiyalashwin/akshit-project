from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def _upload_resume(client) -> int:
    with (FIXTURES / "sample_resume.pdf").open("rb") as f:
        r = client.post("/resumes", files={"file": ("r.pdf", f, "application/pdf")})
    return r.json()["id"]


def test_create_job_with_fixture_excel(isolated_app):
    client, _ = isolated_app
    resume_id = _upload_resume(client)

    with (FIXTURES / "companies_sample.xlsx").open("rb") as f:
        r = client.post(
            "/jobs",
            data={"base_resume_id": str(resume_id)},
            files={
                "excel_file": (
                    "companies_sample.xlsx",
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["row_count"] == 3
    assert body["job_id"] >= 1


def test_create_job_unknown_resume(isolated_app):
    client, _ = isolated_app
    with (FIXTURES / "companies_sample.xlsx").open("rb") as f:
        r = client.post(
            "/jobs",
            data={"base_resume_id": "999"},
            files={
                "excel_file": (
                    "companies_sample.xlsx",
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )
    assert r.status_code == 404


def _create_job(client, resume_id):
    with (FIXTURES / "companies_sample.xlsx").open("rb") as f:
        return client.post(
            "/jobs",
            data={"base_resume_id": str(resume_id)},
            files={
                "excel_file": (
                    "companies_sample.xlsx",
                    f,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )


def test_list_and_detail_round_trip(isolated_app):
    client, _ = isolated_app
    resume_id = _upload_resume(client)
    job_id = _create_job(client, resume_id).json()["job_id"]

    listing = client.get("/jobs").json()
    assert any(j["id"] == job_id for j in listing)
    summary = next(j for j in listing if j["id"] == job_id)
    assert summary["row_count"] == 3
    assert summary["status"] == "queued"

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["id"] == job_id
    assert len(detail["rows"]) == 3
    names = [r["company_name"] for r in detail["rows"]]
    assert names == ["Acme Corp", "Beta Inc", "Gamma LLC"]
    assert detail["rows"][0]["recipient_emails"] == ["hr@acme.com", "jobs@acme.com"]


def test_get_job_not_found(isolated_app):
    client, _ = isolated_app
    assert client.get("/jobs/999").status_code == 404

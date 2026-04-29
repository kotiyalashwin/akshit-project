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

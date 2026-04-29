from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def test_upload_pdf_returns_preview(isolated_app):
    client, _ = isolated_app
    with (FIXTURES / "sample_resume.pdf").open("rb") as f:
        r = client.post(
            "/resumes",
            files={"file": ("sample_resume.pdf", f, "application/pdf")},
        )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["id"] >= 1
    assert body["filename"] == "sample_resume.pdf"
    assert "Jane Doe" in body["extracted_text_preview"]


def test_upload_docx_returns_preview(isolated_app):
    client, _ = isolated_app
    with (FIXTURES / "sample_resume.docx").open("rb") as f:
        r = client.post(
            "/resumes",
            files={
                "file": (
                    "sample_resume.docx",
                    f,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
    assert r.status_code == 200, r.text
    assert "Jane Doe" in r.json()["extracted_text_preview"]


def test_upload_rejects_txt(isolated_app):
    client, _ = isolated_app
    r = client.post(
        "/resumes",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert r.status_code == 400


def _upload_pdf(client, name="sample_resume.pdf"):
    with (FIXTURES / "sample_resume.pdf").open("rb") as f:
        return client.post("/resumes", files={"file": (name, f, "application/pdf")})


def test_list_returns_most_recent_first(isolated_app):
    client, _ = isolated_app
    r1 = _upload_pdf(client, name="first.pdf").json()
    r2 = _upload_pdf(client, name="second.pdf").json()

    listing = client.get("/resumes").json()
    assert [r["id"] for r in listing][:2] == [r2["id"], r1["id"]]
    assert listing[0]["filename"] == "second.pdf"


def test_get_detail_and_delete(isolated_app):
    import os

    client, tmp_path = isolated_app
    created = _upload_pdf(client).json()
    rid = created["id"]

    # detail
    detail = client.get(f"/resumes/{rid}")
    assert detail.status_code == 200
    assert detail.json()["id"] == rid

    # find the stored file
    resumes_dir = tmp_path / "resumes"
    files = list(resumes_dir.glob("*.pdf"))
    assert len(files) == 1
    stored = files[0]
    assert stored.exists()

    # delete
    r = client.delete(f"/resumes/{rid}")
    assert r.status_code == 204
    assert not stored.exists()

    # 404 after delete
    assert client.get(f"/resumes/{rid}").status_code == 404

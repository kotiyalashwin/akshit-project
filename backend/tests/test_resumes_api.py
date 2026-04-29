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

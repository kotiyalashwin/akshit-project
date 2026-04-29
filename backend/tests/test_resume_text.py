from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def test_extract_text_pdf():
    from app.services.resume_text import extract_text

    text = extract_text(FIXTURES / "sample_resume.pdf")
    assert text.strip()
    assert "Jane Doe" in text


def test_extract_text_docx():
    from app.services.resume_text import extract_text

    text = extract_text(FIXTURES / "sample_resume.docx")
    assert text.strip()
    assert "Jane Doe" in text
    assert "Experience" in text


def test_extract_text_unknown_extension(tmp_path):
    from app.services.resume_text import UnsupportedResumeFormat, extract_text

    f = tmp_path / "x.txt"
    f.write_text("hello")
    with pytest.raises(UnsupportedResumeFormat):
        extract_text(f)

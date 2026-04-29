from pathlib import Path
from typing import Union


class UnsupportedResumeFormat(ValueError):
    pass


def _extract_pdf(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    chunks = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(chunks).strip()


def _extract_docx(path: Path) -> str:
    from docx import Document

    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs if p.text).strip()


def extract_text(path: Union[str, Path]) -> str:
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(p)
    if suffix == ".docx":
        return _extract_docx(p)
    raise UnsupportedResumeFormat(f"unsupported extension: {suffix}")

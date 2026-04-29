"""Render markdown -> PDF / DOCX. Single neutral default style for v1."""

from __future__ import annotations

import io
import re

import markdown as md_lib

_HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: Letter; margin: 0.75in; }}
  body {{ font-family: "Helvetica", "Arial", sans-serif; font-size: 11pt; line-height: 1.45; color: #222; }}
  h1 {{ font-size: 22pt; margin: 0 0 .3em; border-bottom: 1px solid #888; padding-bottom: .15em; }}
  h2 {{ font-size: 14pt; margin: 1.1em 0 .35em; color: #333; }}
  h3 {{ font-size: 12pt; margin: .9em 0 .25em; }}
  p {{ margin: .35em 0; }}
  ul {{ margin: .25em 0 .25em 1.2em; }}
  li {{ margin: .1em 0; }}
  strong {{ font-weight: 600; }}
  hr {{ border: 0; border-top: 1px solid #ddd; margin: 1em 0; }}
</style>
</head>
<body>
{body}
</body>
</html>"""


def markdown_to_html(md_text: str) -> str:
    body = md_lib.markdown(
        md_text,
        extensions=["extra", "sane_lists", "tables"],
    )
    return _HTML_TEMPLATE.format(body=body)


def markdown_to_pdf(md_text: str) -> bytes:
    from weasyprint import HTML

    html = markdown_to_html(md_text)
    pdf_bytes = HTML(string=html).write_pdf()
    return pdf_bytes


_HEADER_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_LIST_RE = re.compile(r"^[-*]\s+(.*)$")


def markdown_to_docx(md_text: str) -> bytes:
    """Simple markdown -> DOCX. Headings, paragraphs, bullet lists; no images/tables."""
    from docx import Document

    doc = Document()

    for raw_line in md_text.splitlines():
        line = raw_line.rstrip()
        if not line:
            doc.add_paragraph("")
            continue

        m = _HEADER_RE.match(line)
        if m:
            level = min(len(m.group(1)), 4)
            doc.add_heading(m.group(2).strip(), level=level)
            continue

        m = _LIST_RE.match(line)
        if m:
            doc.add_paragraph(m.group(1).strip(), style="List Bullet")
            continue

        doc.add_paragraph(line)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

"""Google Drive client: parse share links and fetch the JD as plain text."""

from __future__ import annotations

import io
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from google.oauth2.credentials import Credentials


class UnsupportedJDFormat(ValueError):
    pass


_PATTERNS = (
    re.compile(r"/file/d/([A-Za-z0-9_-]+)"),
    re.compile(r"/document/d/([A-Za-z0-9_-]+)"),
    re.compile(r"/spreadsheets/d/([A-Za-z0-9_-]+)"),
    re.compile(r"[?&]id=([A-Za-z0-9_-]+)"),
)


def parse_drive_file_id(url: str) -> str:
    """Extract the file id from common Drive/Docs share URL formats."""
    if not url:
        raise ValueError("empty drive url")
    for pat in _PATTERNS:
        m = pat.search(url)
        if m:
            return m.group(1)
    raise ValueError(f"unrecognized drive url: {url}")


def fetch_jd_text(creds: "Credentials", url: str) -> str:
    """Download the file behind a Drive URL and return plain text."""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload

    file_id = parse_drive_file_id(url)
    service = build("drive", "v3", credentials=creds, cache_discovery=False)

    meta = service.files().get(fileId=file_id, fields="id,name,mimeType").execute()
    mime = meta.get("mimeType", "")

    if mime == "application/vnd.google-apps.document":
        data = service.files().export(fileId=file_id, mimeType="text/plain").execute()
        if isinstance(data, bytes):
            return data.decode("utf-8", errors="replace")
        return str(data)

    if mime == "text/plain":
        request = service.files().get_media(fileId=file_id)
        return _download_to_string(request)

    if mime == "application/pdf":
        from pypdf import PdfReader

        request = service.files().get_media(fileId=file_id)
        raw = _download_to_bytes(request)
        reader = PdfReader(io.BytesIO(raw))
        return "\n".join(p.extract_text() or "" for p in reader.pages).strip()

    raise UnsupportedJDFormat(f"unsupported mime type: {mime}")


def _download_to_bytes(request) -> bytes:
    from googleapiclient.http import MediaIoBaseDownload

    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()


def _download_to_string(request) -> str:
    return _download_to_bytes(request).decode("utf-8", errors="replace")

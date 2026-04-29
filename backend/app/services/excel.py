"""Parse the companies Excel sheet."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Union

from openpyxl import load_workbook


class InvalidExcel(ValueError):
    pass


REQUIRED_HEADERS = ("name", "jd")
OPTIONAL_HEADERS = ("mails",)


def _normalize_header(value: object) -> str:
    return str(value or "").strip().lower()


def _split_emails(raw: object) -> list[str]:
    if raw is None:
        return []
    s = str(raw).strip()
    if not s:
        return []
    return [chunk.strip() for chunk in s.split(",") if chunk.strip()]


def parse_companies(path: Union[str, Path]) -> list[dict]:
    p = Path(path)
    wb = load_workbook(filename=str(p), read_only=True, data_only=True)
    ws = wb.active
    rows_iter: Iterable[tuple] = ws.iter_rows(values_only=True)

    try:
        header_row = next(rows_iter)
    except StopIteration:
        raise InvalidExcel("excel file is empty") from None

    headers = [_normalize_header(c) for c in header_row]
    for required in REQUIRED_HEADERS:
        if required not in headers:
            raise InvalidExcel(f"missing required column: {required.title()}")

    name_idx = headers.index("name")
    jd_idx = headers.index("jd")
    mails_idx = headers.index("mails") if "mails" in headers else None

    parsed: list[dict] = []
    for offset, row in enumerate(rows_iter, start=1):
        if row is None or all(c is None or str(c).strip() == "" for c in row):
            continue
        name = (row[name_idx] if name_idx < len(row) else None) or ""
        jd = (row[jd_idx] if jd_idx < len(row) else None) or ""
        name = str(name).strip()
        jd = str(jd).strip()
        if not name or not jd:
            raise InvalidExcel(
                f"row {offset}: missing required value for "
                f"{'Name' if not name else 'JD'}"
            )
        emails: list[str] = []
        if mails_idx is not None and mails_idx < len(row):
            emails = _split_emails(row[mails_idx])

        parsed.append(
            {
                "company_name": name,
                "jd_drive_link": jd,
                "recipient_emails": emails,
            }
        )

    wb.close()
    return parsed

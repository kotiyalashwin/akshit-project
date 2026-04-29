from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_companies_returns_three_rows():
    from app.services.excel import parse_companies

    rows = parse_companies(FIXTURES / "companies_sample.xlsx")
    assert len(rows) == 3
    assert rows[0]["company_name"] == "Acme Corp"
    assert rows[0]["jd_drive_link"] == "https://drive.google.com/file/d/abc123/view"
    assert rows[0]["recipient_emails"] == ["hr@acme.com", "jobs@acme.com"]
    assert rows[1]["recipient_emails"] == []
    assert rows[2]["recipient_emails"] == ["careers@gamma.io"]


def test_parse_companies_missing_field(tmp_path):
    from openpyxl import Workbook

    from app.services.excel import InvalidExcel, parse_companies

    wb = Workbook()
    ws = wb.active
    ws.append(["Name", "JD", "Mails"])
    ws.append(["Acme", "", "x@y.z"])  # missing JD
    p = tmp_path / "bad.xlsx"
    wb.save(p)

    with pytest.raises(InvalidExcel) as exc:
        parse_companies(p)
    # row index in the message (1-indexed data row)
    assert "row 2" in str(exc.value).lower() or "row 1" in str(exc.value).lower()


def test_parse_companies_missing_header_column(tmp_path):
    from openpyxl import Workbook

    from app.services.excel import InvalidExcel, parse_companies

    wb = Workbook()
    ws = wb.active
    ws.append(["Name", "Description"])  # no JD column
    ws.append(["Acme", "..."])
    p = tmp_path / "no_jd.xlsx"
    wb.save(p)

    with pytest.raises(InvalidExcel):
        parse_companies(p)

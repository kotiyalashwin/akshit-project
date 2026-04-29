import os
from pathlib import Path

import pytest

TOKEN_PATH = Path(__file__).resolve().parents[1] / "data" / "token.json"


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://drive.google.com/file/d/abc123/view", "abc123"),
        ("https://drive.google.com/file/d/abc-123_XYZ/view?usp=sharing", "abc-123_XYZ"),
        ("https://docs.google.com/document/d/def456/edit", "def456"),
        ("https://drive.google.com/open?id=ghi789", "ghi789"),
        ("https://docs.google.com/spreadsheets/d/jkl012/edit", "jkl012"),
    ],
)
def test_parse_drive_file_id(url, expected):
    from app.clients.google_drive import parse_drive_file_id

    assert parse_drive_file_id(url) == expected


def test_parse_drive_file_id_invalid():
    from app.clients.google_drive import parse_drive_file_id

    with pytest.raises(ValueError):
        parse_drive_file_id("https://example.com/no-id")


@pytest.mark.skipif(not TOKEN_PATH.exists(), reason="no token.json present")
def test_fetch_jd_smoke():
    """Optional smoke test — only runs when a real token.json exists."""
    from app.services.google_auth import load_credentials
    from app.clients.google_drive import fetch_jd_text

    creds = load_credentials()
    assert creds is not None
    sample = os.environ.get("JOBIFY_TEST_DRIVE_URL")
    if not sample:
        pytest.skip("JOBIFY_TEST_DRIVE_URL not set")
    text = fetch_jd_text(creds, sample)
    assert isinstance(text, str)
    assert len(text) > 0

import base64
from email import message_from_bytes
from pathlib import Path

import pytest

TOKEN_PATH = Path(__file__).resolve().parents[1] / "data" / "token.json"


def test_build_mime_sets_headers():
    from app.clients.gmail import build_mime

    msg = build_mime(
        to=["a@example.com", "b@example.com"],
        subject="Hello",
        body="Body text.",
    )
    assert msg["To"] == "a@example.com, b@example.com"
    assert msg["Subject"] == "Hello"
    assert msg.get_content().strip() == "Body text."


def test_encode_raw_round_trip():
    from app.clients.gmail import build_mime, encode_raw

    msg = build_mime(to=["x@y.z"], subject="Subj", body="B")
    raw = encode_raw(msg)
    decoded = base64.urlsafe_b64decode(raw)
    parsed = message_from_bytes(decoded)
    assert parsed["Subject"] == "Subj"
    assert parsed["To"] == "x@y.z"


@pytest.mark.skipif(not TOKEN_PATH.exists(), reason="no token.json present")
def test_save_draft_smoke():
    from app.clients.gmail import save_draft
    from app.services.google_auth import load_credentials

    creds = load_credentials()
    assert creds is not None
    draft_id = save_draft(creds, to=["test@example.com"], subject="Jobify smoke", body="Test body")
    assert draft_id

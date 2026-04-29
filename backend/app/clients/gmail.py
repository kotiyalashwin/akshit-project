"""Gmail client: build a MIME message, base64url-encode, save as draft."""

from __future__ import annotations

import base64
from email.message import EmailMessage
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from google.oauth2.credentials import Credentials


def build_mime(
    *,
    to: list[str],
    subject: str,
    body: str,
    sender: str | None = None,
) -> EmailMessage:
    msg = EmailMessage()
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject
    if sender:
        msg["From"] = sender
    msg.set_content(body)
    return msg


def encode_raw(msg: EmailMessage) -> str:
    return base64.urlsafe_b64encode(bytes(msg)).decode()


def save_draft(creds: "Credentials", *, to: list[str], subject: str, body: str) -> str:
    """Create a Gmail draft, return the new draft id."""
    from googleapiclient.discovery import build

    service = build("gmail", "v1", credentials=creds, cache_discovery=False)
    msg = build_mime(to=to, subject=subject, body=body)
    raw = encode_raw(msg)

    result = (
        service.users()
        .drafts()
        .create(userId="me", body={"message": {"raw": raw}})
        .execute()
    )
    return result["id"]

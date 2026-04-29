"""Google OAuth helpers: building the Flow, persisting and refreshing creds."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

from app.core.config import get_settings

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]


def _token_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "token.json"


def build_flow(state: Optional[str] = None) -> Flow:
    s = get_settings()
    client_config = {
        "web": {
            "client_id": s.google_client_id,
            "client_secret": s.google_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [s.google_redirect_uri],
        }
    }
    flow = Flow.from_client_config(client_config, scopes=SCOPES, state=state)
    flow.redirect_uri = s.google_redirect_uri
    return flow


def save_credentials(creds: Credentials) -> Path:
    path = _token_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(creds.to_json())
    return path


def load_credentials() -> Optional[Credentials]:
    path = _token_path()
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    creds = Credentials.from_authorized_user_info(data, scopes=data.get("scopes") or SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        save_credentials(creds)
    return creds


def clear_credentials() -> bool:
    path = _token_path()
    if path.exists():
        path.unlink()
        return True
    return False


def fetch_user_email(creds: Credentials) -> str:
    """Hit Google's userinfo endpoint to learn the email."""
    from googleapiclient.discovery import build

    oauth2 = build("oauth2", "v2", credentials=creds, cache_discovery=False)
    info = oauth2.userinfo().get().execute()
    return info.get("email", "")

"""Node: download the JD from Google Drive into state.jd_text."""

from __future__ import annotations

from typing import Callable

from app.agent.state import AgentState


def make_fetch_jd_node(fetcher: Callable[[object, str], str], creds: object):
    """Returns a node callable that closes over the Drive fetcher + creds."""

    def fetch_jd_node(state: AgentState) -> dict:
        url = state.get("jd_drive_link", "")
        if not url:
            return {"error": "missing jd_drive_link"}
        try:
            text = fetcher(creds, url)
        except Exception as e:  # broad - any drive/parsing failure
            return {"error": f"fetch_jd failed: {e}"}
        if not text or not text.strip():
            return {"error": "empty JD text"}
        return {"jd_text": text}

    return fetch_jd_node

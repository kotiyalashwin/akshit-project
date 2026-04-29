"""Node: hand the email to the Gmail client and stash the draft id."""

from __future__ import annotations

from typing import Callable

from app.agent.state import AgentState


def make_save_draft_node(saver: Callable[..., str], creds: object):
    def save_draft_node(state: AgentState) -> dict:
        try:
            draft_id = saver(
                creds,
                to=state.get("recipient_emails") or [],
                subject=state.get("email_subject", ""),
                body=state.get("email_body", ""),
            )
        except Exception as e:
            return {"error": f"save_draft failed: {e}"}
        return {"gmail_draft_id": draft_id}

    return save_draft_node

"""Node: produce a structured {subject, body} via LLM."""

from __future__ import annotations

from app.agent.prompts.draft_email import DraftEmail, draft_email_prompt
from app.agent.state import AgentState


def make_draft_email_node(llm):
    structured = llm.with_structured_output(DraftEmail)
    chain = draft_email_prompt | structured

    def draft_email_node(state: AgentState) -> dict:
        try:
            result: DraftEmail = chain.invoke(
                {
                    "company_name": state.get("company_name", ""),
                    "jd_text": state.get("jd_text", ""),
                    "tailored_resume_md": state.get("tailored_resume_md", ""),
                }
            )
        except Exception as e:
            return {"error": f"draft_email failed: {e}"}
        if not result.subject.strip() or not result.body.strip():
            return {"error": "empty email subject or body"}
        return {"email_subject": result.subject.strip(), "email_body": result.body.strip()}

    return draft_email_node

"""Node: invoke the LLM with the tailoring prompt."""

from __future__ import annotations

from app.agent.prompts.tailor_resume import tailor_resume_prompt
from app.agent.state import AgentState


def make_tailor_resume_node(llm):
    chain = tailor_resume_prompt | llm

    def tailor_resume_node(state: AgentState) -> dict:
        try:
            resp = chain.invoke(
                {
                    "company_name": state.get("company_name", ""),
                    "jd_text": state.get("jd_text", ""),
                    "base_resume_text": state.get("base_resume_text", ""),
                }
            )
        except Exception as e:
            return {"error": f"tailor_resume failed: {e}"}
        text = resp.content if hasattr(resp, "content") else str(resp)
        if not text or not text.strip():
            return {"error": "empty tailored resume"}
        return {"tailored_resume_md": text.strip()}

    return tailor_resume_node

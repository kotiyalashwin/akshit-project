"""LangGraph wiring for the per-row pipeline.

Edges run linearly: fetch_jd → tailor_resume → draft_email → save_draft → END.
After every node, a conditional edge short-circuits to END if state.error is set.
"""

from __future__ import annotations

from typing import Callable

from langgraph.graph import END, StateGraph

from app.agent.nodes.draft_email import make_draft_email_node
from app.agent.nodes.fetch_jd import make_fetch_jd_node
from app.agent.nodes.save_draft import make_save_draft_node
from app.agent.nodes.tailor_resume import make_tailor_resume_node
from app.agent.state import AgentState


def _route_on_error(next_node: str):
    def _router(state: AgentState) -> str:
        return END if state.get("error") else next_node

    return _router


def build_graph(
    *,
    llm,
    creds,
    drive_fetcher: Callable[[object, str], str],
    gmail_saver: Callable[..., str],
):
    g = StateGraph(AgentState)

    g.add_node("fetch_jd", make_fetch_jd_node(drive_fetcher, creds))
    g.add_node("tailor_resume", make_tailor_resume_node(llm))
    g.add_node("draft_email", make_draft_email_node(llm))
    g.add_node("save_draft", make_save_draft_node(gmail_saver, creds))

    g.set_entry_point("fetch_jd")
    g.add_conditional_edges("fetch_jd", _route_on_error("tailor_resume"))
    g.add_conditional_edges("tailor_resume", _route_on_error("draft_email"))
    g.add_conditional_edges("draft_email", _route_on_error("save_draft"))
    g.add_edge("save_draft", END)

    return g.compile()


def run_for_row(
    state: AgentState,
    *,
    llm,
    creds,
    drive_fetcher: Callable[[object, str], str],
    gmail_saver: Callable[..., str],
) -> AgentState:
    graph = build_graph(
        llm=llm, creds=creds, drive_fetcher=drive_fetcher, gmail_saver=gmail_saver
    )
    final = graph.invoke(state)
    return final  # type: ignore[return-value]

from types import SimpleNamespace

from langchain_core.runnables import RunnableLambda

from app.agent.graph import run_for_row
from app.agent.prompts.draft_email import DraftEmail


class FakeLLM(RunnableLambda):
    """Stand-in for ChatGoogleGenerativeAI: a Runnable that returns a fixed
    message-like object, plus structured-output for the email node."""

    def __init__(self):
        super().__init__(lambda _msgs: SimpleNamespace(content="# Tailored MD"))

    def with_structured_output(self, _cls):
        return RunnableLambda(lambda _: DraftEmail(subject="Hi", body="There " * 10))


def _drive_fetcher_ok(_creds, _url):
    return "the JD body"


def _gmail_saver_ok(_creds, *, to, subject, body):
    return "draft-xyz"


def test_graph_runs_end_to_end_with_fakes():
    state = {
        "company_name": "Acme",
        "jd_drive_link": "https://drive.google.com/file/d/abc/view",
        "recipient_emails": ["hr@acme.com"],
        "base_resume_text": "Resume text",
    }
    final = run_for_row(
        state,
        llm=FakeLLM(),
        creds=None,
        drive_fetcher=_drive_fetcher_ok,
        gmail_saver=_gmail_saver_ok,
    )
    assert final["jd_text"] == "the JD body"
    assert final["tailored_resume_md"] == "# Tailored MD"
    assert final["email_subject"] == "Hi"
    assert final["gmail_draft_id"] == "draft-xyz"
    assert "error" not in final or not final.get("error")


def test_graph_short_circuits_on_fetch_error():
    def boom(_creds, _url):
        raise RuntimeError("nope")

    saved = {"called": False}

    def saver(*a, **kw):
        saved["called"] = True
        return "should-not-happen"

    state = {
        "company_name": "Acme",
        "jd_drive_link": "https://drive.google.com/file/d/abc/view",
        "recipient_emails": ["hr@acme.com"],
        "base_resume_text": "Resume",
    }
    final = run_for_row(
        state,
        llm=FakeLLM(),
        creds=None,
        drive_fetcher=boom,
        gmail_saver=saver,
    )
    assert final.get("error", "").startswith("fetch_jd failed")
    assert "tailored_resume_md" not in final
    assert "gmail_draft_id" not in final
    assert saved["called"] is False

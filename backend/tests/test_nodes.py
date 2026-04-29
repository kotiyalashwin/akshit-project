"""Unit tests for each agent node, with fakes injected."""

from types import SimpleNamespace


def test_fetch_jd_node_success():
    from app.agent.nodes.fetch_jd import make_fetch_jd_node

    captured = {}

    def fake_fetcher(creds, url):
        captured["creds"] = creds
        captured["url"] = url
        return "the JD body"

    node = make_fetch_jd_node(fake_fetcher, "fake-creds")
    out = node({"jd_drive_link": "https://drive.google.com/file/d/abc/view"})
    assert out == {"jd_text": "the JD body"}
    assert captured["creds"] == "fake-creds"


def test_fetch_jd_node_missing_link():
    from app.agent.nodes.fetch_jd import make_fetch_jd_node

    node = make_fetch_jd_node(lambda c, u: "x", None)
    out = node({})
    assert out["error"]


def test_fetch_jd_node_handles_exception():
    from app.agent.nodes.fetch_jd import make_fetch_jd_node

    def boom(creds, url):
        raise RuntimeError("kaboom")

    node = make_fetch_jd_node(boom, None)
    out = node({"jd_drive_link": "https://drive.google.com/file/d/abc/view"})
    assert "fetch_jd failed" in out["error"]


def test_tailor_resume_node():
    from langchain_core.runnables import RunnableLambda

    from app.agent.nodes.tailor_resume import make_tailor_resume_node

    fake_llm = RunnableLambda(
        lambda _msgs: SimpleNamespace(content="# Tailored Resume\n\n- bullet")
    )

    node = make_tailor_resume_node(fake_llm)
    out = node({"company_name": "Acme", "jd_text": "JD", "base_resume_text": "RES"})
    assert out["tailored_resume_md"].startswith("# Tailored Resume")


def test_draft_email_node():
    from langchain_core.runnables import RunnableLambda

    from app.agent.nodes.draft_email import make_draft_email_node
    from app.agent.prompts.draft_email import DraftEmail

    structured = RunnableLambda(
        lambda _msgs: DraftEmail(subject="Hello", body="World body text")
    )

    class FakeLLM:
        def with_structured_output(self, _cls):
            return structured

    node = make_draft_email_node(FakeLLM())
    out = node({"company_name": "Acme", "jd_text": "JD", "tailored_resume_md": "# r"})
    assert out == {"email_subject": "Hello", "email_body": "World body text"}


def test_save_draft_node():
    from app.agent.nodes.save_draft import make_save_draft_node

    captured = {}

    def fake_saver(creds, *, to, subject, body):
        captured.update({"creds": creds, "to": to, "subject": subject, "body": body})
        return "draft-id-123"

    node = make_save_draft_node(fake_saver, "creds-obj")
    out = node(
        {
            "recipient_emails": ["a@b.c"],
            "email_subject": "Subj",
            "email_body": "Body",
        }
    )
    assert out == {"gmail_draft_id": "draft-id-123"}
    assert captured == {"creds": "creds-obj", "to": ["a@b.c"], "subject": "Subj", "body": "Body"}

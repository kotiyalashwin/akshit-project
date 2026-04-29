def test_tailor_prompt_renders():
    from app.agent.prompts.tailor_resume import tailor_resume_prompt

    rendered = tailor_resume_prompt.format(
        company_name="Acme",
        jd_text="JD body",
        base_resume_text="Resume body",
    )
    assert "Acme" in rendered
    assert "JD body" in rendered
    assert "Resume body" in rendered


def test_draft_email_prompt_renders():
    from app.agent.prompts.draft_email import DraftEmail, draft_email_prompt

    rendered = draft_email_prompt.format(
        company_name="Acme",
        jd_text="JD body",
        tailored_resume_md="# Resume",
    )
    assert "Acme" in rendered
    assert "Resume" in rendered

    schema = DraftEmail.model_json_schema()
    assert "subject" in schema["properties"]
    assert "body" in schema["properties"]

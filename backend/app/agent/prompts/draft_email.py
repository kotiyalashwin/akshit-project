from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


class DraftEmail(BaseModel):
    subject: str = Field(..., description="Concise subject line, no boilerplate.")
    body: str = Field(
        ...,
        description=(
            "Polite, specific cover letter / outreach email body. "
            "First-person, plain text, no markdown. 150-250 words."
        ),
    )


SYSTEM = """You write outreach emails for a job seeker. Match the company's tone from the JD.
Be specific about why this candidate fits, but truthful — only use what's grounded in the
tailored resume. Avoid clichés like 'I am writing to express my interest'."""

USER = """Company: {company_name}

Job description:
{jd_text}

Tailored resume (markdown):
{tailored_resume_md}

Write the outreach email now. Return structured JSON with `subject` and `body`."""

draft_email_prompt = ChatPromptTemplate.from_messages(
    [("system", SYSTEM), ("user", USER)]
)

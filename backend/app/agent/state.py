from typing import Optional, TypedDict


class AgentState(TypedDict, total=False):
    company_name: str
    jd_drive_link: str
    recipient_emails: list[str]
    base_resume_text: str
    jd_text: str
    tailored_resume_md: str
    email_subject: str
    email_body: str
    gmail_draft_id: str
    error: Optional[str]

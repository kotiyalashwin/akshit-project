from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """You are an expert resume writer. Tailor the candidate's base resume to the
job description. Keep the candidate's actual experience truthful — do not invent
employment, projects, or skills. Re-order, re-phrase, and emphasize what is most
relevant to this role and company. Preserve a professional, concise tone.

Output **valid GitHub-flavored Markdown** only. No preamble, no commentary."""

USER = """Company: {company_name}

Job description:
{jd_text}

Base resume (plain text):
{base_resume_text}

Produce the tailored resume now."""

tailor_resume_prompt = ChatPromptTemplate.from_messages(
    [("system", SYSTEM), ("user", USER)]
)

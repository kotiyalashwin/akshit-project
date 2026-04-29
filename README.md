# Jobify

An agentic workflow that turns one Excel sheet into a batch of tailored resumes and Gmail drafts.

You give Jobify:
- An Excel file with one row per target company (`Name`, `JD` Google Drive link, optional `Mails` recipient addresses).
- Your base resume (PDF or DOCX).

Jobify:
1. Pulls each Job Description from Google Drive.
2. Tailors your resume to that JD using an LLM agent.
3. Drafts a personalized outreach email and saves it to your Gmail Drafts.

You walk away. You come back to a results dashboard: resume previews, email previews, and the drafts already sitting in Gmail ready to send.

## How it works

```
┌──────────────────────────┐         ┌──────────────────────────────────┐
│   React (Vite) frontend  │ ──HTTP─►│        FastAPI backend           │
│  - Upload page           │ ◄─poll──│   Agent (LangChain + LangGraph)  │
│  - Job status / results  │         │   Google OAuth (Drive + Gmail)   │
│  - Settings              │         │   Gemini LLM                     │
└──────────────────────────┘         │   SQLite + local file storage    │
                                     └──────────────────────────────────┘
```

For each row in your Excel, a LangGraph state machine runs:
`fetch JD from Drive` → `tailor resume` → `draft email` → `save to Gmail Drafts`.

The whole batch runs as a background job; the UI polls for live progress.

## Tech stack

**Backend**
- Python 3.11+ with [uv](https://github.com/astral-sh/uv) as the package manager
- FastAPI
- SQLAlchemy + SQLite
- LangChain + LangGraph
- Google APIs (Drive, Gmail)
- Gemini (Google AI Studio)

**Frontend**
- Vite + React (JavaScript)
- React Router
- Axios
- Tailwind CSS

## Repository layout

```
jobify/
├── backend/        FastAPI service, agent, storage
├── frontend/       Vite + React app
├── README.md       (this file)
└── .env.example    Copy to .env and fill in
```

## Quick start

### Prerequisites

- Python 3.11+ and [uv](https://github.com/astral-sh/uv)
- Node.js 20+ and npm
- A Google Cloud project with OAuth 2.0 Client ID (Drive + Gmail scopes)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Setup

```bash
# 1. Clone and configure
git clone <your-fork-url>
cd jobify
cp .env.example .env
# Open .env and fill in GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET / GEMINI_API_KEY
```

```bash
# 2. Backend
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

```bash
# 3. Frontend (in another terminal)
cd frontend
npm install
npm run dev
```

Then open the URL printed by Vite (default `http://localhost:5173`).

### First run

1. Visit Settings, click **Connect Google**, complete the OAuth consent.
2. Upload your base resume.
3. Click **Start new run**, upload your Excel, confirm.
4. Watch the job progress; once complete, your Gmail Drafts folder will contain one draft per row.

## Excel format

| Column   | Required | Description                                                       |
|----------|----------|-------------------------------------------------------------------|
| `Name`   | yes      | Company name                                                      |
| `JD`     | yes      | Google Drive link to the job description                          |
| `Mails`  | no       | One or more recipient email addresses (comma-separated)           |

## Status

Personal-use single-user tool. v1 generates Gmail **drafts** only — it never sends an email on your behalf.

## License

MIT

# MailPilot

An email intelligence app that turns a Gmail inbox into tracked tasks. It syncs email, analyses it with a locally run language model, and shows what needs doing and by when.

## Features

- **Gmail sync** every minute while the backend runs, with read and archive status updated in Gmail
- **Categories:** Placement, Opportunities, AI & Apps, Work, Personal and Promotion
- **Priority:** interviews, test assessments and university placement mail are marked High
- **Dates:** extracts deadlines and scheduled events, and moves past ones to Historical
- **Task board:** Pending, Completed, Historical and Archived, grouped by company
- **Search** with priority and category filters
- **Replies:** AI drafts you can edit and send within the same conversation
- Marketing email creates no tasks, and repeated reminders in a thread are skipped

## How it works

Gmail API → FastAPI → local LLM and rule-based checks → SQLite → React

The model suggests summaries, action items and context. Python rules handle dates, priority and categories, so these do not depend on the model alone.

## Tech stack

FastAPI, SQLAlchemy, SQLite, APScheduler, React, Vite, Gmail API, and Qwen2.5-1.5B-Instruct served by llama.cpp.

## Setup (Windows)

You need Python, Node.js and llama.cpp.

### 1. Gmail access

Enable the Gmail API in Google Cloud, create a Desktop app OAuth client, and save it as `backend_v2/credentials.json`.

### 2. Model

```powershell
llama-server -hf bartowski/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M --port 8011
```

### 3. Backend

```powershell
cd backend_v2
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app
```

A browser window opens for Google sign-in on first use.

### 4. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### One-click start

After the setup above, double-click `start-mailpilot.bat`.

### Optional settings

| Setting | Where | Purpose |
|---|---|---|
| `MAILPILOT_API_KEY` | Backend environment variable | Require an access key for the API |
| `VITE_API_URL` | `frontend/.env.local` | Use a different backend address |
| `VITE_USER_NAME`, `VITE_USER_EMAIL` | `frontend/.env.local` | Shown in the profile menu |

## Limitations

- Built to run locally for one Gmail account; it is not production-ready.
- A small local model can miss or invent action items.
- Date rules do not cover every wording.
- A task shares its email's dates rather than having its own.

## Privacy

Never commit `credentials.json`, token files or database files.

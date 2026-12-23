# MailPilot

An email intelligence app. It syncs Gmail, categorises emails with a local AI model, pulls out action items, deadlines and events, and turns them into tasks.

## Features

- Gmail sync, with read/unread and archive kept in step
- Categories, priority and summaries
- Task board: Pending, Completed, Historical and Archived, grouped by company
- Marketing emails are labelled Promotion and create no tasks
- AI reply drafts and sending

## Tech stack

FastAPI, SQLite, SQLAlchemy, React with Vite, Gmail API, and Qwen2.5-1.5B-Instruct served by llama.cpp.

## Setup (Windows)

### 1. AI model

Run llama.cpp's server on port 8011:

```powershell
llama-server -hf bartowski/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M --port 8011
```

### 2. Gmail access

Enable the Gmail API in Google Cloud, create a Desktop app OAuth client, and save it as `credentials.json` in the backend folder. Never commit it or `token.json`.

### 3. Backend

```powershell
cd backend_v2
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

A browser window opens for Google sign-in on first use.

### 4. Frontend

```powershell
cd frontend
npm install
npm run dev
```

## Tests

```powershell
python -m pytest test_end_to_end.py test_promotions.py test_duplicates.py test_date_fixes.py test_task_board.py
```

## Limitations

- A small local model can miss or invent action items, so check important emails.
- Dates are interpreted in the computer's local time zone.
- A task uses all the dates in its email, not a date of its own.

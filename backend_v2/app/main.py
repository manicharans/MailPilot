import os
import secrets
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from typing import List, Literal
from app.services.ai_service import classify_scheduled_event
from app.services.ai_service import classify_deadline
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db, SessionLocal
from app.models import Email, EmailSendAttempt, Task
from sqlalchemy.exc import IntegrityError

from app.schemas import (
    EmailCreate,
    EmailResponse,
    EmailActionUpdate,
    SendEmailRequest,
    TaskResponse
)

from app.services.email_sync import (
    sync_gmail_emails,
    sync_gmail_incremental,
    reanalyze_pending_emails
)
from app.services.ai_service import generate_email_reply
from app.services.task_board import build_task_board
from app.services.gmail_service import (
    send_email,
    mark_gmail_email_read,
    mark_gmail_email_unread,
    set_gmail_archived
)


# Initialize database tables
Base.metadata.create_all(bind=engine)


# Request schema for AI reply generation
class ReplyRequest(BaseModel):
    email_id: str
    tone: str = "Professional"
class TaskStatusUpdate(BaseModel):
    status: Literal["pending", "completed", "cancelled", "archived"]
scheduler = BackgroundScheduler()

def automatic_gmail_sync():
    db = SessionLocal()

    try:
        print("Automatic Gmail sync started...")

        result = sync_gmail_incremental(db)

        print("Automatic Gmail sync completed:", result)

    except Exception as error:
        db.rollback()
        print("Automatic Gmail sync failed:", error)

    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        automatic_gmail_sync,
        trigger=IntervalTrigger(minutes=1),
        id="automatic_gmail_sync",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()
    print("MailPilot automatic Gmail sync scheduler started.")

    try:
        yield
    finally:
        scheduler.shutdown(wait=False)
        print("MailPilot scheduler stopped.")

# Initialize FastAPI
app = FastAPI(
    title="MailPilot API V2",
    description="Independent AI-powered Email Management System",
    version="2.0.0",
    lifespan=lifespan
)


# Access key: required for /api when MAILPILOT_API_KEY is set
@app.middleware("http")
async def require_api_key(request: Request, call_next):
    key = os.getenv("MAILPILOT_API_KEY")
    if key and request.method != "OPTIONS" and request.url.path.startswith("/api"):
        given = request.headers.get("x-api-key", "")
        if not secrets.compare_digest(given.encode(), key.encode()):
            return JSONResponse({"detail": "Invalid access key"}, status_code=401)
    return await call_next(request)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# HOME
@app.get("/")
def home():
    return {
        "message": "MailPilot API V2 is running!",
        "database": "Connected"
    }


# HEALTH CHECK
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# CREATE EMAIL
@app.post("/api/emails", response_model=EmailResponse)
def create_email(
    email: EmailCreate,
    db: Session = Depends(get_db)
):
    existing_email = (
        db.query(Email)
        .filter(Email.id == email.id)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    new_email = Email(**email.model_dump())

    db.add(new_email)

    try:
        db.commit()
        db.refresh(new_email)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save email"
        )

    return new_email


# GET ALL EMAILS
@app.get("/api/emails", response_model=List[EmailResponse])
def get_emails(db: Session = Depends(get_db)):
    emails = db.query(Email).filter(
        Email.trashed.isnot(True), Email.deleted.isnot(True)
    ).all()

    for email in emails:
        upcoming_events = []
        historical_events = list(email.historical_dates or [])

        for event in email.scheduled_events or []:
            status = classify_scheduled_event(event)

            if status == "historical":
                historical_events.append(event)
            else:
                upcoming_events.append(event)
        upcoming_deadlines = []

        for deadline in email.deadlines or []:
            status = classify_deadline(deadline)

            if status == "historical":
                historical_events.append(deadline)
            else:
                upcoming_deadlines.append(deadline)

        email.deadlines = upcoming_deadlines

        email.scheduled_events = upcoming_events
        email.historical_dates = list(dict.fromkeys(historical_events))

    return emails

# UPDATE EMAIL ACTIONS

@app.patch(
    "/api/emails/{email_id}/actions",
    response_model=EmailResponse
)
def update_email_actions(
    email_id: str,
    actions: EmailActionUpdate,
    db: Session = Depends(get_db)
):
    email = (
        db.query(Email)
        .filter(Email.id == email_id)
        .first()
    )

    if not email:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    updates = actions.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No actions provided"
        )

    # Synchronise Gmail before updating SQLite.
        # Synchronise Gmail before updating SQLite.
    try:
        if "is_read" in updates:
            if updates["is_read"]:
                mark_gmail_email_read(email.id)
            else:
                mark_gmail_email_unread(email.id)

        if "archived" in updates:
            set_gmail_archived(email.id, updates["archived"])

    except Exception as error:
        # 404 means the message is gone from Gmail: update only our copy.
        status = getattr(getattr(error, "resp", None), "status", None)
        if status != 404:
            print(f"Gmail update failed: {type(error).__name__}: {error}")
            raise HTTPException(
                status_code=502,
                detail="Could not update Gmail. MailPilot was not changed."
            )

    # Apply database updates.
    for field, value in updates.items():
        setattr(email, field, value)

    try:
        db.commit()
        db.refresh(email)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update email actions"
        )

    return email

# GET ALL TASKS
@app.get("/api/tasks", response_model=List[TaskResponse])
def get_tasks(
    status: str = "all",
    db: Session = Depends(get_db)
):
    query = db.query(Task)

    if status != "all":
        if status not in ["pending", "completed", "cancelled", "archived"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid task status"
            )

        query = query.filter(Task.status == status)

    return query.order_by(Task.created_at.desc()).all()

@app.get("/api/tasks/board")
def get_task_board(db: Session = Depends(get_db)):
    return build_task_board(db)


# UPDATE TASK STATUS
@app.patch("/api/tasks/{task_id}", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    update: TaskStatusUpdate,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    task.status = update.status

    try:
        db.commit()
        db.refresh(task)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update task status"
        )

    return task
# GMAIL SYNCHRONIZATION
@app.post("/api/emails/sync")
def sync_emails(
    max_results: int = 10,
    db: Session = Depends(get_db)
):
    if not 1 <= max_results <= 100:
        raise HTTPException(
            status_code=400,
            detail="max_results must be between 1 and 100"
        )

    try:
        result = sync_gmail_emails(db, max_results)

        return {
            "message": "Gmail sync completed successfully",
            **result
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Gmail synchronization failed. Check backend logs."
        )


# REANALYZE EMAILS
@app.post("/api/emails/reanalyze")
def reanalyze_emails(
    limit: int = 10,
    force: bool = False,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    if not 1 <= limit <= 100:
        raise HTTPException(
            status_code=400,
            detail="limit must be between 1 and 100"
        )

    if offset < 0:
        raise HTTPException(
            status_code=400,
            detail="offset cannot be negative"
        )

    try:
        result = reanalyze_pending_emails(
            db,
            limit=limit,
            force=force,
            offset=offset
        )

        return {
            "message": "Email reanalysis completed",
            **result
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Email reanalysis failed. Check backend logs."
        )

# AI REPLY GENERATION
@app.post("/api/replies/generate")
def generate_reply(
    request: ReplyRequest,
    db: Session = Depends(get_db)
):
    email = (
        db.query(Email)
        .filter(Email.id == request.email_id)
        .first()
    )

    if not email:
        raise HTTPException(
            status_code=404,
            detail="Email not found."
        )

    if not email.body and not email.summary:
        raise HTTPException(
            status_code=400,
            detail="Email content is unavailable."
        )

    try:
        reply = generate_email_reply(
            sender=email.sender or "",
            subject=email.subject or "",
            body=email.body or "",
            category=email.category or "Other",
            priority=email.priority or "Medium",
            summary=email.summary or "",
            action_items=email.action_items or [],
            deadlines=email.deadlines or [],
            reply_required=bool(email.reply_required),
            tone=request.tone
        )

        return {
            "message": "Reply generated successfully",
            "reply": reply
        }

    except Exception as error:
        print(f"Reply generation failed: {error}")

        raise HTTPException(
            status_code=500,
            detail="Reply generation failed. Check the backend logs."
        )

import re

def is_non_replyable_email(email):
    if not email:
        return True

    subject = email.subject or ""
    body = email.body or ""
    sender = email.sender or ""

    blocked_phrases = [
        r"don't\s+reply\s+to\s+this\s+mail",
        r"no\s+reply"
    ]

    if any(
        re.search(pattern, subject + "\n" + body, re.IGNORECASE)
        for pattern in blocked_phrases
    ):
        return True

    sender_match = re.search(
        r"[a-z0-9._%+-]*no-?reply@[a-z0-9.-]+\.[a-z]{2,}",
        sender,
        re.IGNORECASE
    )

    return bool(sender_match)

# SEND EMAIL THROUGH GMAIL WITH DUPLICATE PROTECTION

@app.post("/api/emails/send")
def send_email_endpoint(
    request: SendEmailRequest,
    db: Session = Depends(get_db)
):

    original_email = (
        db.query(Email)
        .filter(Email.id == request.email_id)
        .first()
    )

    if not original_email:
        raise HTTPException(
            status_code=404,
            detail="Original email not found."
        )

    if is_non_replyable_email(original_email):
        raise HTTPException(
            status_code=403,
            detail="This email does not accept replies. Sending is blocked."
        )
    # Check whether this request ID was already used
    existing = (
        db.query(EmailSendAttempt)
        .filter(
            EmailSendAttempt.request_id == request.request_id
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "This send request has already been processed or attempted.",
                "status": existing.status,
                "gmail_message_id": existing.gmail_message_id
            }
        )

    # Register the request before contacting Gmail
    attempt = EmailSendAttempt(
        request_id=request.request_id,
        recipient=str(request.recipient),
        subject=request.subject.strip(),
        status="pending"
    )

    db.add(attempt)

    try:
        db.commit()
        db.refresh(attempt)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="This send request has already been registered."
        )

    # Send through Gmail
    try:
        result = send_email(
            to=str(request.recipient),
            subject=request.subject.strip(),
            body=request.body.strip(),
            reply_to_id=original_email.id
        )

        attempt.status = "sent"
        attempt.gmail_message_id = result.get("message_id")

        db.commit()

        return {
            "message": "Email sent successfully",
            "recipient": str(request.recipient),
            "subject": request.subject.strip(),
            "request_id": request.request_id,
            **result
        }

    except Exception as error:
        print(
            f"Gmail sending outcome uncertain: "
            f"{type(error).__name__}: {error}"
        )

        # Do not automatically retry an uncertain send.
        attempt.status = "unknown"

        try:
            db.commit()
        except Exception:
            db.rollback()
            print("Could not update the send-attempt status.")

        raise HTTPException(
            status_code=502,
            detail={
                "message": "The sending outcome is uncertain. Do not retry automatically.",
                "request_id": request.request_id,
                "status": "unknown"
            }
        )

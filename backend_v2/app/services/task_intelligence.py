from sqlalchemy.orm import Session

from app.models import Email, Task



import re
from sqlalchemy.orm import Session

from app.models import Email, Task


from app.services.promotions import is_promotional


def normalize_task_title(text: str) -> str:
    """Normalize wording for conservative duplicate detection."""

    text = (text or "").lower().strip()

    # Remove common introductory phrases.
    text = re.sub(
        r"^(please\s+|kindly\s+|make sure to\s+|ensure that you\s+)",
        "",
        text
    )

    # Normalize common wording variations.
    replacements = {
        "minimum system requirements": "system requirements",
        "latest configuration": "system requirements",
        "laptop/pc": "laptop",
        "laptop/desktop": "computer",
        "log in": "login",
        "sign in": "login",
        "internet connectivity": "internet connection"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\b(the|a|an)\b", "", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text

def classify_task_type(title: str) -> str:
    """
    Identify the type of action represented by a task.
    """

    text = (title or "").lower()

    task_patterns = {
        "Attendance": [
            "attend",
            "join",
            "participate in",
            "take part in"
        ],

        "Confirmation": [
            "confirm",
            "acknowledge",
            "provide confirmation"
        ],

        "Review": [
            "review",
            "check",
            "verify",
            "read",
            "examine"
        ],

        "Access": [
            "log in",
            "login",
            "sign in",
            "download",
            "access the portal"
        ],

        "Communication": [
            "reply",
            "respond",
            "contact",
            "email",
            "call"
        ],

        "Submission": [
            "submit",
            "complete the application",
            "fill out",
            "upload",
            "attach",
            "send the documents",
            "provide the documents"
        ],

        "Preparation": [
            "prepare",
            "update your resume",
            "update resume",
            "get ready"
        ],
    }

    for task_type, keywords in task_patterns.items():
        if any(keyword in text for keyword in keywords):
            return task_type

    return "Other"



def task_key(title: str, email: Email) -> tuple:
    """Tasks match only if both wording and the email's due dates match."""
    return normalize_task_title(title), tuple(sorted(email.deadlines or []))


def create_tasks_from_email(
    db: Session,
    email: Email
):
    """
    Create individual tasks with task-level classification
    and inherited opportunity context.
    """

    created_count = 0

    context = email.context or {}

    organization = context.get("organization") or ""
    opportunity = context.get("opportunity") or ""
    context_type = context.get("context_type") or "Other"

    if is_promotional(email):
        return 0

    # Look across the whole thread, so reminders do not repeat tasks.
    query = db.query(Task, Email).join(Email, Task.source_email_id == Email.id)

    if email.thread_id:
        query = query.filter(Email.thread_id == email.thread_id)
    else:
        query = query.filter(Email.id == email.id)

    rows = query.all()

    # Within one email, the same wording is always a duplicate.
    own_titles = {
        normalize_task_title(task.title)
        for task, source in rows
        if source.id == email.id
    }
    thread_keys = {task_key(task.title, source) for task, source in rows}

    for action_item in email.action_items or []:

        title = action_item.strip()

        if not title:
            continue

        normalized_title = normalize_task_title(title)

        if not normalized_title:
            continue

        if (
            normalized_title in own_titles
            or task_key(title, email) in thread_keys
        ):
            continue

        task = Task(
            title=title,
            status="pending",
            source_email_id=email.id,
            task_type=classify_task_type(title),
            organization=organization,
            opportunity=opportunity,
            context_type=context_type
        )

        db.add(task)
        db.flush()  # make it visible to the next email in this batch

        own_titles.add(normalized_title)
        created_count += 1

    return created_count

import re


def normalize_words(text: str) -> set:
    """Extract meaningful words for comparison."""

    stop_words = {
        "the", "and", "for", "you", "your", "to",
        "of", "in", "on", "a", "an", "is", "are",
        "be", "by", "with", "please", "kindly"
    }

    words = re.findall(r"[a-z0-9]+", (text or "").lower())

    return {
        word for word in words
        if len(word) > 2 and word not in stop_words
    }



def match_completed_tasks(
    db: Session,
    incoming_email: Email
):
    """
    Automatic task completion is temporarily disabled
    until reliable cross-email task matching is implemented.
    """

    return 0

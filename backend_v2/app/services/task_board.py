import re
"""Tasks with their company, due dates and tab."""
from app.models import Email, Task
from app.services.date_status import classify_date_text

PLACEHOLDERS = ("not explicitly", "not mentioned", "not specified", "unknown", "n/a", "none")


SAME_COMPANY = {
    "techmahindra": "Tech Mahindra",
    "technorise": "Tech Mahindra",
    "vit": "VIT",
    "vitsoftskillassessments": "VIT",
}


def company_name(name):
    name = (name or "").strip()
    if name.lower().startswith(PLACEHOLDERS):
        return ""
    # Ignore spaces, dashes and capitals when matching.
    key = "".join(ch for ch in name.lower() if ch.isalnum())
    return SAME_COMPANY.get(key, name)

def group_name(task, email):
    # "... for Valeo Placement Drive" -> "Valeo"
    match = re.search(r"\bfor\s+(.+?)\s+Placement Drive",
                      email.subject or "", re.IGNORECASE)
    return company_name(match.group(1) if match else task.organization)

def task_tab(task: Task, email: Email) -> str:
    if task.status == "archived" or email.archived:
        return "archived"
    if task.status == "completed" or email.completed:
        return "completed"
    dates = (email.deadlines or []) + (email.scheduled_events or [])
    if dates and all(classify_date_text(d) == "historical" for d in dates):
        return "historical"
    return "pending"


def build_task_board(db):
    rows = (
        db.query(Task, Email)
        .join(Email, Task.source_email_id == Email.id)
        .filter(Task.status != "cancelled")
        .filter(Email.trashed.isnot(True), Email.deleted.isnot(True))
        .order_by(Task.id.desc())
        .all()
    )
    return [
        {
            "id": task.id,
            "title": task.title,
            "status": task.status,
            "tab": task_tab(task, email),
            "organization": group_name(task, email),
            "opportunity": task.opportunity or "",
            "subject": email.subject or "",
            "dates": (email.deadlines or []) + (email.scheduled_events or []),
            # A task is locked when its whole email is completed or archived.
            "locked": bool(email.archived or email.completed),
        }
        for task, email in rows
    ]

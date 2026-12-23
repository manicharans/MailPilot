"""Fill empty company details on old emails and tasks. Nothing else changes."""
import shutil
from datetime import datetime

from app.database import SessionLocal
from app.models import Email, Task
from app.services.ai_service import analyze_email

FIELDS = ("organization", "opportunity", "context_type")

backup = f"mailpilot_before_context_{datetime.now():%Y%m%d_%H%M%S}.db"
shutil.copy("mailpilot.db", backup)
print("Backup:", backup)

db = SessionLocal()
ids = {row[0] for row in db.query(Task.source_email_id).all()}
emails = [e for e in db.query(Email).filter(Email.id.in_(ids)) if not e.context]

for number, email in enumerate(emails, 1):
    try:
        context = analyze_email(
            email.sender or "", email.subject or "", email.body or "",
            email_date=email.email_date
        ).get("context") or {}
    except Exception as error:
        print(f"{number}/{len(emails)} skipped: {error}")
        continue

    email.context = context
    for task in db.query(Task).filter(Task.source_email_id == email.id):
        for field in FIELDS:
            if not getattr(task, field):
                setattr(task, field, context.get(field))
    db.commit()
    print(f"{number}/{len(emails)} {context.get('organization') or '(no company)'}")

db.close()

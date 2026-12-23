"""Clear "Nvidia" where the email never mentions it. Preview; use --apply."""
import shutil
import sys
from datetime import datetime

from app.database import SessionLocal
from app.models import Email, Task

db = SessionLocal()
wrong = []
for email in db.query(Email):
    text = f"{email.sender} {email.subject} {email.body}".lower()
    tasks = db.query(Task).filter(Task.source_email_id == email.id).all()
    names = [(email.context or {}).get("organization")]
    names += [task.organization for task in tasks]
    if "Nvidia" in names and "nvidia" not in text:
        wrong.append((email, tasks))
        print(f"{email.sender}: {email.subject}")

print(f"{len(wrong)} email(s) wrongly labelled Nvidia.")
if "--apply" in sys.argv and wrong:
    backup = f"mailpilot_before_cleanup_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy("mailpilot.db", backup)
    for email, tasks in wrong:
        email.context = None
        for task in tasks:
            task.organization = task.opportunity = task.context_type = None
    db.commit()
    print("Saved. Backup:", backup)
else:
    print("Preview only. Nothing changed.")
db.close()

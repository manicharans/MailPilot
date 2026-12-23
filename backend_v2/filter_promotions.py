"""Hide pending tasks from marketing emails. Preview by default; use --apply."""
import shutil
import sys
from datetime import datetime

from app.database import SessionLocal
from app.models import Email, Task
from app.services.promotions import is_promotional

db = SessionLocal()
total = 0
matched = []
for email in db.query(Email).order_by(Email.sender):
    tasks = db.query(Task).filter(
        Task.source_email_id == email.id, Task.status == "pending").all()
    if tasks and is_promotional(email):
        print(f"\n{email.sender}\n  {email.subject}")
        for task in tasks:
            print(f"    - {task.title}")
        matched += tasks

print(f"\n{len(matched)} task(s) from marketing emails.")
if "--apply" in sys.argv and matched:
    backup = f"mailpilot_before_promotions_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy("mailpilot.db", backup)
    for task in matched:
        task.status = "cancelled"
    db.commit()
    print("Saved. Backup:", backup)
else:
    print("Preview only. Nothing changed.")
db.close()

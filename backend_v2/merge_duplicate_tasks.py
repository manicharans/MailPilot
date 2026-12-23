"""Cancel duplicate pending tasks. Preview by default; use --apply to save."""
import shutil
import sys
from datetime import datetime

from app.database import SessionLocal
from app.models import Email, Task
from app.services.task_intelligence import task_key

apply = "--apply" in sys.argv
db = SessionLocal()

rows = (
    db.query(Task, Email)
    .join(Email, Task.source_email_id == Email.id)
    .filter(Task.status != "cancelled")
    .order_by(Task.id)
    .all()
)
# Completed tasks come first, so they are the ones kept.
rows.sort(key=lambda row: row[0].status != "completed")

seen = {}
duplicates = []
for task, email in rows:
    key = (email.thread_id or email.id, task_key(task.title, email))
    if key in seen and task.status == "pending":
        duplicates.append((task, seen[key]))
    else:
        seen.setdefault(key, task)

for task, kept in duplicates:
    print(f"#{task.id} duplicates #{kept.id}: {task.title}")
print(f"{len(duplicates)} duplicate(s) out of {len(rows)} task(s).")

if apply and duplicates:
    backup = f"mailpilot_before_merge_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy("mailpilot.db", backup)
    for task, _ in duplicates:
        task.status = "cancelled"
    db.commit()
    print(f"Saved. Backup: {backup}")
else:
    print("Preview only. Nothing changed.")
db.close()

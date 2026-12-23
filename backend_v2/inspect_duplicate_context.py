
from collections import defaultdict
from app.database import SessionLocal
from app.models import Email, Task
from app.services.task_intelligence import normalize_task_title

db = SessionLocal()

try:
    tasks = db.query(Task).order_by(Task.id).all()
    groups = defaultdict(list)

    for task in tasks:
        key = normalize_task_title(task.title)
        if key:
            groups[key].append(task)

    for normalized, items in groups.items():
        if len(set(t.source_email_id for t in items)) < 2:
            continue

        print("\n" + "=" * 70)
        print("TASK GROUP:", normalized)
        print("OCCURRENCES:", len(items))

        for task in items:
            email = db.query(Email).filter(
                Email.id == task.source_email_id
            ).first()

            subject = email.subject if email else "Email not found"

            print(
                f"Task ID: {task.id} | "
                f"Email subject: {subject}"
            )

finally:
    db.close()

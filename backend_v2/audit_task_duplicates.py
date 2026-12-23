
from collections import defaultdict
from app.database import SessionLocal
from app.models import Task
from app.services.task_intelligence import normalize_task_title

db = SessionLocal()

try:
    tasks = db.query(Task).order_by(Task.source_email_id, Task.id).all()

    grouped = defaultdict(list)

    for task in tasks:
        normalized = normalize_task_title(task.title)

        if normalized:
            key = (task.source_email_id, normalized)
            grouped[key].append(task)

    duplicates = {
        key: items
        for key, items in grouped.items()
        if len(items) > 1
    }

    print("Total tasks:", len(tasks))
    print("Duplicate groups found:", len(duplicates))

    for (email_id, normalized), items in duplicates.items():
        print("\nSource email:", email_id)
        print("Normalized title:", normalized)

        for task in items:
            print(
                f"  Task ID: {task.id} | "
                f"Status: {task.status} | "
                f"Title: {task.title}"
            )

finally:
    db.close()

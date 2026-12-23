
from collections import defaultdict
from app.database import SessionLocal
from app.models import Task
from app.services.task_intelligence import normalize_task_title

db = SessionLocal()

try:
    tasks = db.query(Task).order_by(Task.id).all()
    groups = defaultdict(list)

    for task in tasks:
        normalized = normalize_task_title(task.title)

        if normalized:
            groups[normalized].append(task)

    duplicates = {
        title: items
        for title, items in groups.items()
        if len(set(t.source_email_id for t in items)) > 1
    }

    print("Total tasks:", len(tasks))
    print("Cross-email duplicate groups:", len(duplicates))

    for title, items in duplicates.items():
        print("\nNormalized title:", title)
        print("Occurrences:", len(items))
        for task in items:
            print(
                f"Task {task.id} | {task.status} | "
                f"Email: {task.source_email_id} | {task.title}"
            )
        print("-" * 60)

finally:
    db.close()

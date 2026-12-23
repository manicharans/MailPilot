
from itertools import combinations
from app.database import SessionLocal
from app.models import Task
from app.services.task_intelligence import normalize_words

db = SessionLocal()

try:
    tasks = db.query(Task).order_by(Task.id).all()
    candidates = []

    for task_a, task_b in combinations(tasks, 2):
        if task_a.source_email_id == task_b.source_email_id:
            continue

        words_a = normalize_words(task_a.title)
        words_b = normalize_words(task_b.title)

        common = words_a & words_b

        if len(common) >= 2:
            candidates.append({
                "task_a": task_a,
                "task_b": task_b,
                "common": common
            })

    candidates.sort(
        key=lambda item: len(item["common"]),
        reverse=True
    )

    print("Total tasks:", len(tasks))
    print("Cross-email candidate pairs:", len(candidates))

    for item in candidates[:50]:
        a = item["task_a"]
        b = item["task_b"]

        print("\nCommon words:", ", ".join(sorted(item["common"])))
        print(f"Task {a.id} [{a.status}]: {a.title}")
        print(f"Task {b.id} [{b.status}]: {b.title}")
        print("-" * 60)

finally:
    db.close()


from app.database import SessionLocal
from app.models import Email, Task
from app.services.task_intelligence import create_tasks_from_email

db = SessionLocal()

try:
    email = db.query(Email).filter(
        Email.id == "1a226c5b440cbfd1"
    ).first()

    if not email:
        print("DHL email not found.")
    else:
        email.action_items = [
            "Verify system requirements",
            "Verify the system requirements",
            "Please verify system requirements",
            "MAILPILOT DEDUP TEST TASK"
        ]

        created = create_tasks_from_email(db, email)

        print("Tasks created by function:", created)
        print("Temporary tasks added:", len(db.new))

finally:
    db.rollback()
    db.close()
    print("Database rollback completed. No test changes saved.")


from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import analyze_email
from app.services.task_intelligence import create_tasks_from_email

EMAIL_IDS = [
    "1a226c5b440cbfd1",  # DHL
    "1a2644fd2ffc6b18"   # Canva
]

db = SessionLocal()

try:
    for email_id in EMAIL_IDS:
        email = db.query(Email).filter(
            Email.id == email_id
        ).first()

        if not email:
            print("Email not found:", email_id)
            continue

        analysis = analyze_email(
            sender=email.sender or "",
            subject=email.subject or "",
            body=email.body or ""
        )

        email.category = analysis["category"]
        email.priority = analysis["priority"]
        email.summary = analysis["summary"]
        email.action_items = analysis["action_items"]
        email.deadlines = analysis["deadlines"]
        email.scheduled_events = analysis["scheduled_events"]
        email.historical_dates = analysis["historical_dates"]
        email.reply_required = analysis["reply_required"]

        created = create_tasks_from_email(db, email)

        db.commit()

        print("\nEMAIL:", email.subject)
        print("CATEGORY:", email.category)
        print("ACTION ITEMS:", email.action_items)
        print("NEW TASKS:", created)

except Exception:
    db.rollback()
    raise

finally:
    db.close()

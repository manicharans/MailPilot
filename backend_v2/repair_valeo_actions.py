from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import analyze_email
from app.services.task_intelligence import create_tasks_from_email

db = SessionLocal()

try:
    email = (
        db.query(Email)
        .filter(
            Email.subject ==
            "Congratulations! You're Eligible for Valeo Placement Drive"
        )
        .first()
    )

    if not email:
        print("Email not found.")
    else:
        analysis = analyze_email(
            sender=email.sender,
            subject=email.subject,
            body=email.body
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

        print("Email analysis updated.")
        print("Action items:", email.action_items)
        print("New tasks created:", created)

except Exception:
    db.rollback()
    raise

finally:
    db.close()

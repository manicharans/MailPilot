
from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import analyze_email

db = SessionLocal()

try:
    email = (
        db.query(Email)
        .filter(Email.subject.ilike("%DHL%"))
        .first()
    )

    if not email:
        print("DHL email not found in database.")

    else:
        print("Updating DHL assessment email...")

        result = analyze_email(
            sender=email.sender or "",
            subject=email.subject or "",
            body=email.body or ""
        )

        email.category = result["category"]
        email.priority = result["priority"]
        email.summary = result["summary"]
        email.action_items = result["action_items"]
        email.deadlines = result["deadlines"]
        email.scheduled_events = result["scheduled_events"]
        email.historical_dates = result["historical_dates"]
        email.reply_required = result["reply_required"]

        db.commit()

        print("\nDHL email updated successfully!")
        print("Category:", email.category)
        print("Priority:", email.priority)
        print("Deadlines:", email.deadlines)
        print("Scheduled events:", email.scheduled_events)

except Exception as error:
    db.rollback()
    print("Update failed:", error)

finally:
    db.close()

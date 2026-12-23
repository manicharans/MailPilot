
from app.database import SessionLocal
from app.models import Email, Task
from app.services.ai_service import analyze_email


EMAIL_IDS = [
    "1a250dc0beedbb8b",  # Webinar email
    "1a24fafc4e6892f2",  # OpenAI model update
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

        print("\nReanalysing:", email.subject)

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

        # Reconcile existing tasks without resetting
        # the status of tasks that are still valid.
        existing_tasks = db.query(Task).filter(
            Task.source_email_id == email.id
        ).all()

        new_titles = {
            title.strip().casefold()
            for title in email.action_items or []
        }

        existing_titles = set()

        for task in existing_tasks:
            normalized_title = task.title.strip().casefold()
            existing_titles.add(normalized_title)

            if normalized_title not in new_titles:
                task.status = "cancelled"

        for title in email.action_items or []:
            normalized_title = title.strip().casefold()

            if normalized_title not in existing_titles:
                db.add(Task(
                    title=title,
                    status="pending",
                    source_email_id=email.id
                ))

        db.commit()

        print("Action items:", email.action_items)
        print("Deadlines:", email.deadlines)
        print("Historical dates:", email.historical_dates)
        print("Scheduled events:", email.scheduled_events)

    print("\nTARGETED REANALYSIS COMPLETED")

except Exception:
    db.rollback()
    raise

finally:
    db.close()

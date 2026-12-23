
from app.database import SessionLocal
from app.models import Email, Task
from app.services.ai_service import extract_historical_dates

db = SessionLocal()

try:
    webinar_id = "1a250dc0beedbb8b"
    model_id = "1a24fafc4e6892f2"

    # Repair webinar email
    webinar = db.query(Email).filter(
        Email.id == webinar_id
    ).first()

    if webinar:
        webinar.historical_dates = extract_historical_dates(
            webinar.body or ""
        )

        pending_tasks = db.query(Task).filter(
            Task.source_email_id == webinar_id,
            Task.status == "pending"
        ).all()

        webinar.action_items = [
            task.title for task in pending_tasks
        ]

    # Repair OpenAI model-update email
    model_email = db.query(Email).filter(
        Email.id == model_id
    ).first()

    if model_email:
        model_email.historical_dates = extract_historical_dates(
            model_email.body or ""
        )

    db.commit()

    print("DATABASE REPAIR COMPLETED")

    for email_id in [webinar_id, model_id]:
        email = db.query(Email).filter(
            Email.id == email_id
        ).first()

        print("\nEMAIL:", email.subject)
        print("ACTION ITEMS:", email.action_items)
        print("DEADLINES:", email.deadlines)
        print("HISTORICAL:", email.historical_dates)

except Exception:
    db.rollback()
    raise

finally:
    db.close()

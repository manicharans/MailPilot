"""Re-read dates for emails whose subject you give. Replaces their old dates."""
import sys

from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import extract_dates_and_events
from app.services.date_status import email_sent_at

db = SessionLocal()
for subject in sys.argv[1:]:
    for email in db.query(Email).filter(Email.subject == subject):
        deadlines, events = extract_dates_and_events(
            email.body or "", email_sent_at(email.email_date))
        email.deadlines, email.scheduled_events = deadlines, events
        print(f"{subject}: deadlines {deadlines} events {events}")
db.commit()
db.close()

"""Recheck dates and marketing category on saved emails. Preview; use --apply."""
import shutil
import sys
from datetime import datetime

from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import extract_dates_and_events
from app.services.date_status import email_sent_at
from app.services.promotions import is_promotional

db = SessionLocal()
changed = 0
for email in db.query(Email):
    found = extract_dates_and_events(email.body or "", email_sent_at(email.email_date))
    old = (list(email.deadlines or []), list(email.scheduled_events or []), email.category)
    email.deadlines = old[0] + [d for d in found[0] if d not in old[0]]
    email.scheduled_events = old[1] + [d for d in found[1] if d not in old[1]]
    if is_promotional(email):
        email.category = "Promotion"
    new = (email.deadlines, email.scheduled_events, email.category)
    if new != old:
        changed += 1
        print(f"{email.subject}\n  deadlines {new[0]}  events {new[1]}  category {old[2]} -> {new[2]}")

print(f"{changed} email(s) would change.")
if "--apply" in sys.argv and changed:
    backup = f"mailpilot_before_refresh_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy("mailpilot.db", backup)
    db.commit()
    print("Saved. Backup:", backup)
else:
    db.rollback()
    print("Preview only. Nothing changed.")
db.close()

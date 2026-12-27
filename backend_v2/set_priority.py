"""Raise saved interview and VIT placement emails to High. Preview; use --apply."""
import sys

from app.database import SessionLocal
from app.models import Email
from app.services.priority import is_high_priority

db = SessionLocal()
count = 0
for email in db.query(Email):
    if email.priority != "High" and is_high_priority(
            email.sender, email.subject, email.body, email.category):
        email.priority = "High"
        count += 1
        print(f"{email.sender}: {email.subject}")

print(f"{count} email(s) would become High.")
if "--apply" in sys.argv:
    db.commit()
    print("Saved.")
else:
    db.rollback()
    print("Preview only. Nothing changed.")
db.close()

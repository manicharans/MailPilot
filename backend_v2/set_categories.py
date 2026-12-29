"""Re-sort saved emails into categories. Preview by default; use --apply."""
import shutil
import sys
from collections import Counter
from datetime import datetime

from app.database import SessionLocal
from app.models import Email
from app.services.categories import categorize

db = SessionLocal()
totals = Counter()
changed = 0
for email in db.query(Email):
    new = categorize(email.sender, email.subject, email.body, email.category)
    totals[new] += 1
    if new != email.category:
        print(f"{email.category} -> {new}: {email.subject}")
        email.category = new
        changed += 1

print(f"\n{changed} email(s) would change. Totals: {dict(totals)}")
if "--apply" in sys.argv and changed:
    backup = f"mailpilot_before_categories_{datetime.now():%Y%m%d_%H%M%S}.db"
    shutil.copy("mailpilot.db", backup)
    db.commit()
    print("Saved. Backup:", backup)
else:
    db.rollback()
    print("Preview only. Nothing changed.")
db.close()

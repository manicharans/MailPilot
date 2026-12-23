
from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import analyze_email
import json

db = SessionLocal()

try:
    email = db.query(Email).filter(
        Email.id == "1a2644fd2ffc6b18"
    ).first()

    if not email:
        print("Email not found")
    else:
        result = analyze_email(
            sender=email.sender or "",
            subject=email.subject or "",
            body=email.body or ""
        )

        print(json.dumps(result, indent=4, ensure_ascii=False))
        print("\nTOTAL ACTION ITEMS:", len(result["action_items"]))

finally:
    db.close()

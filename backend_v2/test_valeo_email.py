
from app.database import SessionLocal
from app.models import Email
from app.services.ai_service import analyze_email
import json

db = SessionLocal()

email = (
    db.query(Email)
    .filter(
        Email.subject ==
        "Congratulations! You're Eligible for Valeo Placement Drive"
    )
    .first()
)

if not email:
    print("Email not found")
else:
    result = analyze_email(
        sender=email.sender,
        subject=email.subject,
        body=email.body
    )

    print(json.dumps(result, indent=4))

    print("\nTOTAL ACTION ITEMS:",
          len(result["action_items"]))

db.close()

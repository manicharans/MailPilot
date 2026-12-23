
from app.services.ai_service import analyze_email
import json

result = analyze_email(
    sender="placement@vitap.ac.in",
    subject="Important: Placement Drive Instructions",
    body="""
    Dear Students,

    Please complete the following steps before the placement drive:

    1. Log in to the placement portal.
    2. Confirm your participation.
    3. Download your hall ticket.
    4. Update your resume.
    5. Check the assessment schedule.

    Please complete all these activities before 20 December 2026.

    Regards,
    Placement Cell
    """
)

print(json.dumps(result, indent=4, ensure_ascii=False))
print("\nTOTAL ACTION ITEMS:", len(result["action_items"]))

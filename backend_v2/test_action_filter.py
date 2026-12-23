
from app.services.ai_service import apply_email_rules

analysis = {
    "category": "Work",
    "priority": "Medium",
    "summary": "Complete placement drive requirements.",
    "action_items": [
        "Log in to the placement portal",
        "Confirm your participation",
        "Download your hall ticket",
        "Update your resume",
        "Check the assessment schedule"
    ],
    "deadlines": [],
    "scheduled_events": [],
    "historical_dates": [],
    "reply_required": False
}

result = apply_email_rules(
    analysis=analysis,
    sender="placement@vitap.ac.in",
    subject="Placement Drive Instructions",
    body="""
    Please complete these five activities:
    Log in, confirm participation, download your hall ticket,
    update your resume and check the assessment schedule.
    """
)

print("ACTIONS AFTER PYTHON FILTERING:")
for index, action in enumerate(result["action_items"], 1):
    print(f"{index}. {action}")

print("TOTAL:", len(result["action_items"]))


from datetime import datetime, timedelta
from app.services.ai_service import apply_email_rules

today = datetime.now().date()

test_cases = [
    ("Overdue", -2, "High"),
    ("Due tomorrow", 1, "High"),
    ("Due in 5 days", 5, "Medium"),
    ("Due in 10 days", 10, "Medium"),
]

for name, offset, expected in test_cases:

    deadline = (
        today + timedelta(days=offset)
    ).strftime("%d %b %Y")

    body = f"The submission deadline is {deadline}."

    analysis = {
        "category": "Work",
        "priority": "Medium",
        "summary": "Test",
        "action_items": [],
        "deadlines": [],
        "scheduled_events": [],
        "historical_dates": [],
        "reply_required": False
    }

    result = apply_email_rules(
        analysis,
        sender="recruitment@example.com",
        subject="Assessment",
        body=body
    )

    actual = result["priority"]

    print(
        f"{name}: Expected={expected}, "
        f"Actual={actual}, "
        f"{'PASS' if actual == expected else 'FAIL'}"
    )

    assert actual == expected

print("\nDATE PRIORITY TESTS PASSED")

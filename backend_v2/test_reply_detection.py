
from app.services.ai_service import apply_email_rules

test_cases = [
    ("Could you share your availability?", True),
    ("What time would work for you?", True),
    ("Please send your updated resume.", True),
    ("Can you provide the requested documents?", True),
    ("Please confirm your attendance.", True),
    ("Enjoy our special discount today!", False),
]

for body, expected in test_cases:
    analysis = {
        "category": "Personal",
        "priority": "Low",
        "summary": "Test email",
        "action_items": [],
        "deadlines": [],
        "scheduled_events": [],
        "historical_dates": [],
        "reply_required": False
    }

    result = apply_email_rules(
        analysis,
        sender="sender@example.com",
        subject="Test email",
        body=body
    )

    actual = result["reply_required"]

    print(
        f"Expected: {expected} | "
        f"Actual: {actual} | "
        f"{'PASS' if actual == expected else 'FAIL'} | "
        f"{body}"
    )

    assert actual == expected

print("\nREPLY DETECTION TESTS PASSED")

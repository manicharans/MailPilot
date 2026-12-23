
import re

from app.services.ai_service import (
    generate_email_reply,
    validate_generated_reply,
    validate_reply_structure,
)

test_cases = [
    {
        "name": "Informational email",
        "subject": "Project Status Update",
        "body": "The project review has been completed. This update is for your information.",
        "category": "Work",
        "priority": "Low",
        "reply_required": True,
        "tone": "Professional",
        "expected_fallback": True,
    },
    {
        "name": "Availability request",
        "subject": "Meeting Availability",
        "body": "Could you share your availability for a meeting next week?",
        "category": "Work",
        "priority": "Medium",
        "reply_required": True,
        "tone": "Professional",
        "expected_fallback": False,
    },
    {
        "name": "Document request",
        "subject": "Document Submission",
        "body": "Could you please share the requested project documents?",
        "category": "Work",
        "priority": "Medium",
        "reply_required": True,
        "tone": "Professional",
        "expected_fallback": False,
    },
    {
        "name": "Interview invitation",
        "subject": "Interview Invitation",
        "body": "You are invited to an interview. Please review the invitation.",
        "category": "Work",
        "priority": "Medium",
        "reply_required": True,
        "tone": "Professional",
        "expected_fallback": True,
    },
    {
        "name": "Promotional email",
        "subject": "Special Offer",
        "body": "Explore our latest products and special discounts.",
        "category": "Promotion",
        "priority": "Low",
        "reply_required": True,
        "tone": "Professional",
        "expected_fallback": True,
    },
]

results = []

for case in test_cases:
    print("\n" + "=" * 60)
    print("TEST:", case["name"])
    print("=" * 60)

    try:
        reply = generate_email_reply(
            sender="sender@example.com",
            subject=case["subject"],
            body=case["body"],
            category=case["category"],
            priority=case["priority"],
            summary="Test email.",
            action_items=[],
            deadlines=[],
            reply_required=case["reply_required"],
            tone=case["tone"],
        )

        validate_generated_reply(reply)
        validate_reply_structure(reply)

        print(reply)
        print("\nRESULT: PASS")

        results.append((case["name"], "PASS"))

    except Exception as error:
        print("REPLY REJECTED:", error)
        results.append((case["name"], "REJECTED"))

print("\n" + "=" * 60)
print("LIVE MODEL TEST SUMMARY")
print("=" * 60)

for name, result in results:
    print(f"{name}: {result}")

print(
    f"\nAccepted: {sum(r == 'PASS' for _, r in results)}"
    f"/{len(results)}"
)
print(
    f"Rejected: {sum(r == 'REJECTED' for _, r in results)}"
    f"/{len(results)}"
)

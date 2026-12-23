
import json
from unittest.mock import patch

from app.services.ai_service import analyze_email


def run_test(name, mock_analysis, sender, subject, body):
    mock_response = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(mock_analysis)
                }
            }
        ]
    }

    with patch("app.services.ai_service.httpx.post") as mock_post:
        mock_post.return_value.raise_for_status.return_value = None
        mock_post.return_value.json.return_value = mock_response

        result = analyze_email(
            sender=sender,
            subject=subject,
            body=body
        )

    print(f"\n--- {name} ---")
    print("Category:", result["category"])
    print("Priority:", result["priority"])
    print("Action items:", result["action_items"])
    print("Reply required:", result["reply_required"])

    return result


# TEST 1: INTERVIEW EMAIL

interview_analysis = {
    "category": "Work",
    "priority": "High",
    "summary": "Interview invitation.",
    "action_items": ["Confirm interview availability"],
    "deadlines": [],
    "scheduled_events": [],
    "historical_dates": [],
    "reply_required": True
}

interview_result = run_test(
    "INTERVIEW EMAIL",
    interview_analysis,
    "recruitment@example.com",
    "Interview Invitation",
    "Your interview is scheduled for 20 December 2026. Please confirm your availability."
)

assert interview_result["category"] == "Work"
assert interview_result["priority"] == "Medium"
assert interview_result["reply_required"] is True
assert len(interview_result["scheduled_events"]) > 0


# TEST 2: PROMOTIONAL EMAIL

promotion_analysis = {
    "category": "Promotion",
    "priority": "Low",
    "summary": "A promotional discount offer.",
    "action_items": ["Shop now", "Explore our products"],
    "deadlines": [],
    "scheduled_events": [],
    "historical_dates": [],
    "reply_required": False
}

promotion_result = run_test(
    "PROMOTIONAL EMAIL",
    promotion_analysis,
    "offers@example.com",
    "Special Discount - Limited Time Offer",
    "Enjoy 30% discount today. Shop now and explore our products."
)

assert promotion_result["category"] == "Promotion"
assert promotion_result["priority"] == "Low"
assert promotion_result["reply_required"] is False
assert promotion_result["action_items"] == []

print("\nBOTH AI PIPELINE TESTS PASSED")

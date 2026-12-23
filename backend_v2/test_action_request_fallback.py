
from unittest.mock import patch

from app.services.ai_service import generate_email_reply

test_cases = [
    {
        "name": "Availability request",
        "subject": "Meeting Availability",
        "body": "Could you share your availability for next week?",
        "expected_fallback": True,
    },
    {
        "name": "Document request",
        "subject": "Project Documents",
        "body": "Could you send the requested documents?",
        "expected_fallback": True,
    },
    {
        "name": "Ordinary project discussion",
        "subject": "Project Discussion",
        "body": "Could you share your thoughts on this idea?",
        "expected_fallback": False,
    },
]

for case in test_cases:
    with patch("app.services.ai_service.httpx.post") as mock_post:
        if not case["expected_fallback"]:
            mock_post.return_value.raise_for_status.return_value = None
            mock_post.return_value.json.return_value = {
                "choices": [
                    {
                        "message": {
                            "content": (
                                "Subject: Re: Project Discussion\n\n"
                                "Hello,\n\n"
                                "Thank you for sharing your idea. "
                                "I appreciate the discussion.\n\n"
                                "Best regards,"
                            )
                        }
                    }
                ]
            }

        reply = generate_email_reply(
            sender="sender@example.com",
            subject=case["subject"],
            body=case["body"],
            category="Work",
            priority="Medium",
            summary="Test email.",
            action_items=[],
            deadlines=[],
            reply_required=True,
            tone="Professional",
        )

        if case["expected_fallback"]:
            assert not mock_post.called
            assert "I acknowledge receipt" in reply
        else:
            assert mock_post.called

        print(f"{case['name']}: PASS")

print("\nACTION REQUEST FALLBACK TESTS PASSED")

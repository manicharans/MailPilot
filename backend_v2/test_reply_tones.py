
import json
from unittest.mock import patch

from app.services.ai_service import generate_email_reply

mock_replies = {
    "Professional": (
        "Subject: Re: Interview Invitation\n\n"
        "Hello,\n\n"
        "Thank you for sharing the interview invitation. "
        "I acknowledge receipt and appreciate the information.\n\n"
        "Best regards,"
    ),
    "Friendly": (
        "Subject: Re: Interview Invitation\n\n"
        "Hello,\n\n"
        "Thanks for sharing the interview invitation. "
        "I appreciate you keeping me informed.\n\n"
        "Best regards,"
    ),
    "Concise": (
        "Subject: Re: Interview Invitation\n\n"
        "Hello,\n\n"
        "Thank you for the interview invitation. "
        "I acknowledge receipt.\n\n"
        "Best regards,"
    )
}

for tone, expected_reply in mock_replies.items():

    mock_response = {
        "choices": [
            {
                "message": {
                    "content": expected_reply
                }
            }
        ]
    }

    with patch(
        "app.services.ai_service.httpx.post"
    ) as mock_post:

        mock_post.return_value.raise_for_status.return_value = None
        mock_post.return_value.json.return_value = mock_response

        reply = generate_email_reply(
            sender="recruitment@example.com",
            subject="Project Discussion",
            body="Could you share your thoughts on the proposed project approach?",
            category="Work",
            priority="Medium",
            summary="Interview invitation received.",
            action_items=[],
            deadlines=[],
            reply_required=True,
            tone=tone
        )

        payload = mock_post.call_args.kwargs["json"]
        user_prompt = payload["messages"][1]["content"]

        expected_tones = {
            "Professional": "polished, respectful and professional",
            "Friendly": "warm, natural and friendly",
            "Concise": "brief, direct and limited to essential information"
        }

        assert expected_tones[tone] in user_prompt

        print(f"{tone}: PASS")

print("\nREPLY TONE TESTS PASSED")

from unittest.mock import patch

from app.services.ai_service import generate_email_reply


invitation_cases = [
    ("Interview Invitation", "You are invited to an interview."),
    ("Invitation for Interview", "Please review the details."),
    ("Interview Schedule", "Your interview has been scheduled."),
    ("Assessment Invitation", "You are invited to an assessment."),
    ("Assessment Link", "Please use the assessment link."),
    ("Invitation to Attend", "You are invited to attend."),
]

for subject, body in invitation_cases:
    with patch("app.services.ai_service.httpx.post") as mock_post:
        reply = generate_email_reply(
            sender="recruitment@example.com",
            subject=subject,
            body=body,
            category="Work",
            priority="Medium",
            summary="Recruitment-related email.",
            action_items=[],
            deadlines=[],
            reply_required=True,
            tone="Professional"
        )

        assert not mock_post.called, (
            f"Expected invitation fallback for: {subject}"
        )
        assert "Hello," in reply
        print(f"Invitation detected: {subject} — PASS")


normal_email_cases = [
    (
        "Assessment Results",
        "Your assessment results are now available."
    ),
    (
        "Interview Process Update",
        "The interview process has been completed."
    ),
    (
        "Project Discussion",
        "Could you share your thoughts on the project?"
    ),
]

mock_reply = {
    "choices": [
        {
            "message": {
                "content": (
                    "Subject: Re: Project Update\n\n"
                    "Hello,\n\n"
                    "Thank you for sharing the update. "
                    "I appreciate the information.\n\n"
                    "Best regards,"
                )
            }
        }
    ]
}

for subject, body in normal_email_cases:
    with patch("app.services.ai_service.httpx.post") as mock_post:
        mock_post.return_value.raise_for_status.return_value = None
        mock_post.return_value.json.return_value = mock_reply

        generate_email_reply(
            sender="sender@example.com",
            subject=subject,
            body=body,
            category="Work",
            priority="Medium",
            summary="General email update.",
            action_items=[],
            deadlines=[],
            reply_required=True,
            tone="Professional"
        )

        assert mock_post.called, (
            f"Expected normal Qwen generation for: {subject}"
        )
        print(f"Normal email detected: {subject} — PASS")


print("\nINVITATION DETECTION TESTS PASSED")

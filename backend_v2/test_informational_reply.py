
from unittest.mock import patch

from app.services.ai_service import generate_email_reply

reply = generate_email_reply(
    sender="updates@example.com",
    subject="Project Status Update",
    body=(
        "The project review has been completed. "
        "This update is shared for your information."
    ),
    category="Work",
    priority="Low",
    summary="Project review completed.",
    action_items=[],
    deadlines=[],
    reply_required=True,
    tone="Professional"
)

assert "Subject: Re: Project Status Update" in reply
assert "Hello," in reply
assert "Thank you for sharing this update." in reply
assert "Best regards," in reply

print("Informational reply structure: PASS")

# Confirm Qwen was not called.
with patch("app.services.ai_service.httpx.post") as mock_post:
    generate_email_reply(
        sender="updates@example.com",
        subject="Project Status Update",
        body="This is an informational update. No action is required.",
        category="Work",
        priority="Low",
        summary="Informational update.",
        action_items=[],
        deadlines=[],
        reply_required=True,
        tone="Professional"
    )

    assert not mock_post.called

print("Informational fallback bypasses Qwen: PASS")
print("\nINFORMATIONAL REPLY TESTS PASSED")

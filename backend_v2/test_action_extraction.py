
from app.services.ai_service import analyze_email

test_emails = [
    {
        "name": "Promotional email",
        "sender": "Make <info@make.com>",
        "subject": "Build an always-on agent and stop paying for form fills",
        "body": """
        Monitor rollout without watching dashboards.
        Turn customer conversations into new business.
        Explore our latest automation platform.
        """
    },
    {
        "name": "Required action email",
        "sender": "OpenAI",
        "subject": "[Action required] Update your OpenAI models",
        "body": """
        Please update your OpenAI models before
        December 11, 2026.
        """
    },
    {
        "name": "Placement email",
        "sender": "Placement Office",
        "subject": "Placement Drive Participation",
        "body": """
        Please log in to your placement portal,
        confirm your participation and view the
        additional details about the drive.
        """
    }
]

for email in test_emails:
    print("\n" + "=" * 60)
    print("TEST:", email["name"])

    result = analyze_email(
        sender=email["sender"],
        subject=email["subject"],
        body=email["body"]
    )

    print("Category:", result["category"])
    print("Action items:", result["action_items"])
    print("Deadlines:", result["deadlines"])
    print("Scheduled events:", result["scheduled_events"])


from app.services.ai_service import extract_dates_and_events

test_cases = [
    (
        "DHL assessment",
        """
        The assessment is valid from
        30/11/2026 18:00 till 30/11/2026 19:00.
        """
    ),
    (
        "Technical interview",
        """
        Your technical interview is scheduled
        for 2 December 2026 at 10:00 AM.
        """
    ),
    (
        "Application deadline",
        """
        Please submit your application by
        5 December 2026.
        """
    ),
    (
        "Payment deadline",
        """
        Your payment is due before
        10 December 2026.
        """
    ),
    (
        "Meeting",
        """
        The project meeting will be held
        on 3 December 2026 at 11:00 AM.
        """
    ),
    (
        "Relative date",
        """
        Your appointment is scheduled for tomorrow
        at 10 AM.
        """
    )
]

for name, body in test_cases:
    deadlines, events = extract_dates_and_events(body)

    print("\n" + "=" * 45)
    print("TEST:", name)
    print("Deadlines:", deadlines)
    print("Scheduled events:", events)

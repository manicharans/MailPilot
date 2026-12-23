
from app.services.ai_service import (
    is_deadline_context,
    is_event_context
)

tests = [
    ("Submit your application by 20 December 2026.", True, False),
    ("Registration closes on 18 December 2026.", True, False),
    ("Your interview is scheduled for 22 December 2026.", False, True),
    ("The webinar will be held on 25 December 2026.", False, True),
    ("Your payment is due before 19 December 2026.", True, False),
    ("The workshop will begin on 21 December 2026.", False, True),
    ("We received your application on 10 December 2026.", False, False),
]

for text, expected_deadline, expected_event in tests:
    actual_deadline = is_deadline_context(text)
    actual_event = is_event_context(text)

    passed = (
        actual_deadline == expected_deadline
        and actual_event == expected_event
    )

    print(
        f"{'PASS' if passed else 'FAIL'} | "
        f"Deadline: {actual_deadline} | "
        f"Event: {actual_event} | {text}"
    )

    assert passed

print("\nEVENT AND DEADLINE TESTS PASSED")

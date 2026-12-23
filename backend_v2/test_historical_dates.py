
from datetime import datetime, timedelta
from app.services.ai_service import extract_historical_dates

past_date = (
    datetime.now() - timedelta(days=10)
).strftime("%d %B %Y")

future_date = (
    datetime.now() + timedelta(days=10)
).strftime("%d %B %Y")

tests = [
    (
        f"The interview was conducted on {past_date}.",
        True
    ),
    (
        f"The meeting took place on {past_date}.",
        True
    ),
    (
        f"The application deadline is {past_date}.",
        False
    ),
    (
        f"The next interview is scheduled for {future_date}.",
        False
    )
]

for body, expected in tests:
    result = extract_historical_dates(body)

    passed = bool(result) == expected

    print(
        f"{'PASS' if passed else 'FAIL'} | "
        f"Expected historical: {expected} | "
        f"Extracted: {result}"
    )

    assert passed

print("\nHISTORICAL DATE TESTS PASSED")


from app.services.ai_service import analyze_email

test_cases = [
    {
        "name": "Recruitment Email",
        "sender": "hr@company.com",
        "subject": "Application shortlisted - Technical Interview",
        "body": """
        Congratulations! Your application has been shortlisted.
        Your technical interview is scheduled for 30 November 2026
        at 10:00 AM.
        Please confirm your availability by today.
        """
    },
    {
        "name": "Assessment Email",
        "sender": "assessment@company.com",
        "subject": "Invitation for Online Assessment",
        "body": """
        You are invited to complete the online assessment.
        The assessment is scheduled for 30 November 2026
        from 6:00 PM to 7:00 PM.
        Please complete the assessment during this time.
        """
    },
    {
        "name": "Promotional Email",
        "sender": "offers@store.com",
        "subject": "Mega Shopping Sale - 50% Discount",
        "body": """
        Enjoy up to 50% off on selected products.
        Shop now and explore our latest offers.
        This is a promotional announcement.
        """
    }
]

for test in test_cases:
    print("\n" + "=" * 55)
    print(f"TEST: {test['name']}")
    print("=" * 55)

    try:
        result = analyze_email(
            sender=test["sender"],
            subject=test["subject"],
            body=test["body"]
        )

        for key, value in result.items():
            print(f"{key}: {value}")

    except Exception as error:
        print(f"ERROR: {error}")


from app.services.ai_service import analyze_email

result = analyze_email(
    sender="assessment@merittrac.com",
    subject="Invite For Assessment - DHL_ITS_Cognitive_Abilities",
    body="""
    You have been invited to take the DHL assessment.

    The assessment is valid from
    30/11/2026 18:00 till 30/11/2026 19:00.

    Please complete the assessment during this period.
    """
)

print("\nDHL ASSESSMENT TEST")
print("-------------------")

for key, value in result.items():
    print(f"{key}: {value}")


from app.services.ai_service import analyze_email

result = analyze_email(
    sender="hr@example.com",
    subject="Interview Results",
    body="""
    Your technical interview was conducted on
    25 November 2026.

    The examination results were announced on
    28 November 2026.
    """
)

print("\nHISTORICAL AI ANALYSIS")
for key, value in result.items():
    print(f"{key}: {value}")

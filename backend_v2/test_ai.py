
from app.services.ai_service import analyze_email

result = analyze_email(
    sender="hr@example.com",
    subject="Technical Interview Scheduled",
    body="""
    Dear Candidate,

    Your technical interview is scheduled for
    30 November 2026 at 10:00 AM.

    Please confirm your availability by today.

    Regards,
    HR Team
    """
)

print("\n========== MAILPILOT AI ANALYSIS ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")

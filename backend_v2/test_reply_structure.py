
from app.services.ai_service import validate_reply_structure

valid_reply = """Subject: Re: Project Update

Hello,

Thank you for sharing the project update.

Best regards,
"""

invalid_replies = [
    "Hello,\nThank you for the update.\nBest regards,",
    "Subject: Re: Update\n\nThank you for the update.\nBest regards,",
    "Subject: Re: Update\n\nHello,\n\nBest regards,",
    """Subject: Re: Update

Hello,

We are committed to providing the best possible support.

Best regards,
""",
]

assert validate_reply_structure(valid_reply) == valid_reply
print("Valid structure: PASS")

for reply in invalid_replies:
    try:
        validate_reply_structure(reply)
        raise AssertionError("Invalid reply was accepted.")
    except ValueError:
        print("Invalid structure rejected: PASS")

print("\nREPLY STRUCTURE TESTS PASSED")

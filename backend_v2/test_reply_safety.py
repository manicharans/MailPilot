
from app.services.ai_service import (
    sanitize_email_for_reply,
    sanitize_generated_reply,
)

# TEST 1: Remove sensitive information from incoming email
email_body = """
Hello,

Your interview is scheduled for Monday.
Your password is ABC123.
Your OTP is 987654.
Please visit https://example.com/interview for details.
Thank you.
"""

cleaned_email = sanitize_email_for_reply(email_body)

assert "password" not in cleaned_email.lower()
assert "987654" not in cleaned_email
assert "ABC123" not in cleaned_email
assert "https://example.com/interview" not in cleaned_email
assert "[link removed]" in cleaned_email
assert "interview is scheduled" in cleaned_email.lower()

print("Incoming email sanitisation: PASS")


# TEST 2: Remove URLs and email addresses from generated replies
generated_reply = """
Hello,

Thank you for the information.
Please contact support@example.com.
Visit https://example.com for more details.

Best regards,
"""

cleaned_reply = sanitize_generated_reply(generated_reply)

assert "support@example.com" not in cleaned_reply
assert "https://example.com" not in cleaned_reply
assert "Thank you for the information." in cleaned_reply

print("URL and email removal: PASS")


# TEST 3: Remove placeholders
generated_reply = """
Hello,

I will submit the document by [deadline].
Thank you.

Best regards,
"""

cleaned_reply = sanitize_generated_reply(generated_reply)

assert "[deadline]" not in cleaned_reply

print("Placeholder removal: PASS")


# TEST 4: Remove credential-related lines
generated_reply = """
Hello,

Thank you for your email.
My password is ABC123.
My login credentials are confidential.

Best regards,
"""

cleaned_reply = sanitize_generated_reply(generated_reply)

assert "password" not in cleaned_reply.lower()
assert "ABC123" not in cleaned_reply
assert "login credentials" not in cleaned_reply.lower()
assert "Thank you for your email." in cleaned_reply

print("Credential removal: PASS")


print("\nREPLY SAFETY TESTS PASSED")

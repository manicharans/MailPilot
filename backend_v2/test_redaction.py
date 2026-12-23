from app.schemas import redact_sensitive_content

test_text = """
Your username: charan123
Your password: Secret123!
Your OTP: 123456
Normal email content.
"""

result = redact_sensitive_content(test_text)

print(result)

assert "Secret123!" not in result
assert "123456" not in result
assert "charan123" not in result

print("\nRedaction test passed!")
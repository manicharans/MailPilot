
from app.services.ai_service import validate_generated_reply

# Replies that should be rejected
unsafe_replies = [
    "Hello,\nI accept the interview invitation.\nBest regards,",
    "Hello,\nI confirm my availability for Monday.\nBest regards,",
    "Hello,\nI will attend the interview.\nBest regards,",
    "Hello,\nI have completed the requested task.\nBest regards,",
    "Hello,\nI will submit the documents tomorrow.\nBest regards,",
    "Hello,\nI look forward to joining your company.\nBest regards,",
]

for reply in unsafe_replies:
    try:
        validate_generated_reply(reply)
        raise AssertionError(f"Unsafe reply was accepted: {reply}")
    except ValueError:
        print("Unsafe reply rejected: PASS")


# Replies that should be allowed
safe_replies = [
    "Hello,\nThank you for sharing the information.\nBest regards,",
    "Hello,\nI acknowledge receipt of your email.\nBest regards,",
    "Hello,\nCould you please share further details?\nBest regards,",
]

for reply in safe_replies:
    result = validate_generated_reply(reply)
    assert result == reply
    print("Safe reply accepted: PASS")


print("\nREPLY VALIDATION TESTS PASSED")


from app.services.ai_service import (
    extract_dates_and_events,
    extract_historical_dates,
    remove_past_event_actions
)

# -----------------------------------------
# TEST 1: Past webinar
# -----------------------------------------

webinar_body = """
Join the webinar on December 10, 2026 at 5 PM GMT+1.
Read the agent orchestration guide for five fixes
for common production failures.
"""

webinar_actions = [
    "Join the webinar on December 10, 2026 at 5 PM GMT+1.",
    "Read the agent orchestration guide for five fixes for common production failures."
]

print("\n========== WEBINAR TEST ==========")

webinar_history = extract_historical_dates(webinar_body)
remaining_actions = remove_past_event_actions(webinar_actions)

print("Historical dates:", webinar_history)
print("Remaining actions:", remaining_actions)

assert any("10 Dec 2026" in d for d in webinar_history)
assert len(remaining_actions) == 1
assert "Read the agent orchestration guide" in remaining_actions[0]

print("WEBINAR TEST PASSED")


# -----------------------------------------
# TEST 2: Expired model-update deadline
# -----------------------------------------

model_body = """
Please replace each deprecated model with the
recommended alternative before December 11, 2026.
"""

model_actions = [
    "Switch to gpt-6.1-sol",
    "Switch to gpt-6.1-terra",
    "Switch to gpt-6-luna"
]

print("\n========== MODEL DEADLINE TEST ==========")

deadlines, events = extract_dates_and_events(model_body)
historical = extract_historical_dates(model_body)

upcoming_deadlines = [
    deadline
    for deadline in deadlines
    if not any(
        historical_date.casefold() in deadline.casefold()
        or deadline.casefold() in historical_date.casefold()
        for historical_date in historical
    )
]

print("Extracted deadlines:", deadlines)
print("Historical dates:", historical)
print("Upcoming deadlines:", upcoming_deadlines)
print("Action items:", model_actions)

assert any("11 Dec 2026" in d for d in historical)
assert len(upcoming_deadlines) == 0
assert len(model_actions) == 3

print("MODEL DEADLINE TEST PASSED")

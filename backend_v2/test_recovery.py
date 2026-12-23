
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import SyncState, Email
from app.services import email_sync as sync_module


# Create isolated test database
engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(engine)

TestSession = sessionmaker(bind=engine)
db = TestSession()


# Simulate Gmail HTTP 404
class FakeResponse:
    status = 404


class FakeHttpError(Exception):
    resp = FakeResponse()


# Save original functions
original_get_history = sync_module.get_gmail_history
original_get_history_id = sync_module.get_current_history_id
original_fetch = sync_module.fetch_all_inbox_emails
original_http_error = sync_module.HttpError


try:
    # Establish an existing checkpoint
    db.add(SyncState(
        id="gmail",
        history_id="OLD_HISTORY"
    ))
    db.commit()

    # Simulate expired Gmail history
    def fake_get_history(history_id):
        raise FakeHttpError("History expired")

    def fake_get_history_id():
        return "TEST_HISTORY_100"

    # Prepare 51 test emails
    test_emails = []

    for i in range(51):
        test_emails.append({
            "id": f"TEST_EMAIL_{i}",
            "sender": "test@example.com",
            "subject": f"Recovery test {i}",
            "body": "Test recovery email",
            "summary": "Existing test summary",
            "label_ids": ["INBOX"]
        })

    pages = {
        None: {
            "emails": test_emails[:25],
            "next_page_token": "PAGE_2"
        },
        "PAGE_2": {
            "emails": test_emails[25:50],
            "next_page_token": "PAGE_3"
        },
        "PAGE_3": {
            "emails": test_emails[50:],
            "next_page_token": None
        }
    }

    def fake_fetch(max_results=25, page_token=None):
        return pages[page_token]

    # Apply mocked Gmail functions
    sync_module.get_gmail_history = fake_get_history
    sync_module.get_current_history_id = fake_get_history_id
    sync_module.fetch_all_inbox_emails = fake_fetch
    sync_module.HttpError = FakeHttpError

    # Batch 1
    result1 = sync_module.sync_gmail_incremental(db)

    state = sync_module.get_gmail_sync_state(db)

    assert result1["recovery_in_progress"] is True
    assert state.history_id == "OLD_HISTORY"
    assert state.recovery_page_token == "PAGE_2"

    print("Batch 1 passed:", result1["inserted"], "emails")
    print("Checkpoint preserved:", state.history_id)

    # Batch 2
    result2 = sync_module.sync_gmail_incremental(db)

    state = sync_module.get_gmail_sync_state(db)

    assert result2["recovery_in_progress"] is True
    assert state.recovery_page_token == "PAGE_3"
    assert state.history_id == "OLD_HISTORY"

    print("Batch 2 passed:", result2["inserted"], "emails")
    print("Next page saved:", state.recovery_page_token)

    # Batch 3
    result3 = sync_module.sync_gmail_incremental(db)

    state = sync_module.get_gmail_sync_state(db)

    assert result3["recovery_in_progress"] is False
    assert state.history_id == "TEST_HISTORY_100"
    assert state.recovery_page_token is None
    assert state.recovery_in_progress is False

    total_emails = db.query(Email).count()

    assert total_emails == 51

    print("Batch 3 passed:", result3["inserted"], "email")
    print("Final checkpoint:", state.history_id)
    print("Total recovered emails:", total_emails)
    print("Recovery completed:", not state.recovery_in_progress)

    print("\nFULL PAGINATED RECOVERY TEST PASSED")

finally:
    sync_module.get_gmail_history = original_get_history
    sync_module.get_current_history_id = original_get_history_id
    sync_module.fetch_all_inbox_emails = original_fetch
    sync_module.HttpError = original_http_error

    db.close()
    engine.dispose()

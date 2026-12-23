
import uuid

from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models import EmailSendAttempt


db = SessionLocal()
test_id = str(uuid.uuid4())

try:
    # First request: register successfully
    first_attempt = EmailSendAttempt(
        request_id=test_id,
        recipient="test@example.com",
        subject="Duplicate protection test",
        status="pending"
    )

    db.add(first_attempt)
    db.commit()

    print("PASS: First request registered.")

    # Second request: check whether the ID already exists
    existing = (
        db.query(EmailSendAttempt)
        .filter(EmailSendAttempt.request_id == test_id)
        .first()
    )

    if existing:
        print("PASS: Duplicate request detected.")

    # Verify the database's unique constraint too
    duplicate_attempt = EmailSendAttempt(
        request_id=test_id,
        recipient="test@example.com",
        subject="Duplicate protection test",
        status="pending"
    )

    db.add(duplicate_attempt)

    try:
        db.commit()
        print("FAIL: Database accepted a duplicate ID.")

    except IntegrityError:
        db.rollback()
        print("PASS: Database rejected the duplicate ID.")

finally:
    # Remove the temporary test record
    db.rollback()

    db.query(EmailSendAttempt).filter(
        EmailSendAttempt.request_id == test_id
    ).delete(synchronize_session=False)

    db.commit()
    db.close()

    print("Test record cleaned up.")

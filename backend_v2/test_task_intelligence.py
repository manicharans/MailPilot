
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Email, Task
from app.services.task_intelligence import match_completed_tasks

engine = create_engine("sqlite:///:memory:")
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

db = TestingSession()

# Original placement email
original = Email(
    id="original001",
    subject="Placement Drive Participation",
    body="Log in to your placement portal, confirm participation and view drive details."
)
db.add(original)
db.commit()

# Create the three original tasks
for title in [
    "Log in to the placement portal",
    "Confirm participation",
    "View drive details"
]:
    db.add(Task(
        title=title,
        status="pending",
        source_email_id=original.id
    ))

db.commit()


def test_confirmation(email_id, subject, body):
    incoming = Email(
        id=email_id,
        subject=subject,
        body=body
    )
    db.add(incoming)
    db.commit()

    count = match_completed_tasks(db, incoming)
    db.commit()

    print(f"\n{subject}")
    print("Tasks completed:", count)


# Test 1: Relevant confirmation
test_confirmation(
    "confirm001",
    "Placement Drive Confirmed",
    "Your placement drive is confirmed."
)

# Check that all three tasks were completed
tasks = db.query(Task).all()
print("Final task statuses:", [task.status for task in tasks])



# Reset tasks for the next tests
for task in db.query(Task).all():
    task.status = "pending"
    task.completed_by_email_id = None
db.commit()

# Test 2: Negative confirmation
test_confirmation(
    "negative001",
    "Placement Drive Update",
    "Your placement drive is not confirmed yet."
)

print(
    "Statuses after negative email:",
    [task.status for task in db.query(Task).all()]
)

# Reset tasks again
for task in db.query(Task).all():
    task.status = "pending"
    task.completed_by_email_id = None
db.commit()

# Test 3: Unrelated confirmation
test_confirmation(
    "unrelated001",
    "Bank Account Registration Confirmed",
    "Your bank account registration has been confirmed successfully."
)

print(
    "Statuses after unrelated email:",
    [task.status for task in db.query(Task).all()]
)


db.close()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Email, Task
from app.services.task_intelligence import create_tasks_from_email


def test_thread_duplicates():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False)()

    def add(id, thread, deadline):
        email = Email(id=id, thread_id=thread, deadlines=[deadline],
                      action_items=["Submit the form"])
        db.add(email)
        db.flush()
        return create_tasks_from_email(db, email)

    assert add("1", "t1", "02 Dec 2026") == 1
    assert add("2", "t1", "02 Dec 2026") == 0  # reminder
    assert add("3", "t1", "09 Dec 2026") == 1  # new due date
    assert add("4", "t2", "02 Dec 2026") == 1  # different thread
    assert db.query(Task).count() == 3

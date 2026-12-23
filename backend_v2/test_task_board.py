from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Email, Task
from app.services.task_board import build_task_board


def test_tabs():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    cases = [
        ("pending", "pending", [], False),
        ("completed", "completed", [], False),
        ("archived", "archived", [], False),
        ("historical", "pending", ["5 Jan 2020 10:00 AM"], False),
        ("archived", "pending", [], True),
    ]
    for i, (_, status, dates, archived) in enumerate(cases):
        db.add(Email(id=str(i), deadlines=dates, archived=archived))
        db.add(Task(title=str(i), status=status, source_email_id=str(i)))
    db.commit()
    tabs = {t["title"]: t["tab"] for t in build_task_board(db)}
    assert tabs == {str(i): case[0] for i, case in enumerate(cases)}

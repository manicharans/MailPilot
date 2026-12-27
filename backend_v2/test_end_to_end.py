import json
from datetime import datetime
from unittest.mock import MagicMock, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Email
from app.services import ai_service, email_sync
from app.services.task_board import build_task_board
from app.services.date_status import classify_date_text


def run(body):
    reply = MagicMock()
    reply.json.return_value = {"choices": [{"message": {"content": json.dumps(
        {"category": "Work", "summary": "x", "action_items": ["Submit the report"]})}}]}
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    with patch.object(ai_service.httpx, "post", return_value=reply):
        email_sync.process_email_batch(db, [{
            "id": "1", "sender": "a@b.com", "subject": "Report", "body": body,
            "email_date": "Tue, 01 Dec 2020 09:00:00 +0530"}])
    return db.query(Email).one(), build_task_board(db)[0]


def test_expired_deadline_reaches_historical_tab():
    email, task = run("Please submit the report by tomorrow 5 PM.")
    assert email.deadlines == ["02 Dec 2020 05:00 PM"]
    assert task["tab"] == "historical"


def test_common_date_styles():
    for text in ("5th December 2020", "05.12.2020", "5-Dec-2020", "December 5",
                 "5 December"):
        email, _ = run(f"Please submit the report by {text}.")
        assert email.deadlines == ["05 Dec 2020"], (text, email.deadlines)


def test_times_are_kept():
    sent = datetime(2020, 12, 1, 9, 0)
    for text in ("today 11:30 AM", "today by 11:30 AM", "11:30 AM today"):
        deadlines, _ = ai_service.extract_dates_and_events(f"Submit it by {text}.", sent)
        assert deadlines == ["01 Dec 2020 11:30 AM"], (text, deadlines)
    _, events = ai_service.extract_dates_and_events(
        "Your assessment is scheduled for tomorrow between 6pm and 7pm.", sent)
    assert events == ["02 Dec 2020, 6PM to 7PM"]
    assert classify_date_text(events[0], datetime(2020, 12, 2, 18, 30)) == "ongoing"
    assert classify_date_text(events[0], datetime(2020, 12, 2, 19, 30)) == "historical"


def test_need_to_is_a_deadline():
    deadlines, _ = ai_service.extract_dates_and_events(
        "You need to give your project review 1 today by 11:30 AM in my cabin",
        datetime(2020, 12, 1, 9, 0))
    assert deadlines == ["01 Dec 2020 11:30 AM"]


def test_interview_invitation_is_an_event():
    body = ("You have been invited for an Online interview.\n\nDate and Time: "
            "*28/12/2026* at *10:30:00*. (Timings are as per GMT+05:30)")
    deadlines, events = ai_service.extract_dates_and_events(
        body, datetime(2026, 12, 26, 18, 28))
    assert (deadlines, events) == ([], ["28 Dec 2026 10:30 AM"])
    now = datetime(2026, 12, 28, 9, 0)
    assert classify_date_text(events[0], now) == "upcoming"

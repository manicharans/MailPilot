import json
from datetime import datetime
from unittest.mock import patch, MagicMock

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Email, Task
from app.services import ai_service, email_sync
from app.services.date_status import classify_date_text

NOW = datetime(2026, 12, 22, 12, 0)


def test_status():
    cases = {
        "5 Jan 2020 10:00 AM": "historical",
        "22 Dec 2026": "upcoming",
        "21 Dec 2026": "historical",
        "22 Dec 2026 11:00 AM": "historical",
        "22 Dec 2026 05:00 PM": "upcoming",
        "22 Dec 2026, 11 AM to 1 PM": "ongoing",
        "22/12/2026 09:00 till 22/12/2026 10:00": "historical",
        "23/12/2026 10 AM to 11 AM": "upcoming",
        "soon": "unknown",
    }
    for text, expected in cases.items():
        assert classify_date_text(text, NOW) == expected, text


def test_sync_uses_sent_date_and_saves_context():
    reply = {"category": "Work", "summary": "x", "action_items": ["Submit the form"],
             "context": {"organization": "Acme", "opportunity": "Drive", "context_type": "Job"}}
    response = MagicMock()
    response.json.return_value = {"choices": [{"message": {"content": json.dumps(reply)}}]}
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()

    with patch.object(ai_service.httpx, "post", return_value=response):
        email_sync.process_email_batch(db, [{
            "id": "1", "sender": "a@b.com", "subject": "Form",
            "email_date": "Tue, 01 Dec 2026 09:00:00 +0530",
            "body": "Please submit the form by tomorrow.",
        }])

    assert db.query(Email).one().deadlines == ["02 Dec 2026"]
    assert db.query(Email).one().context["organization"] == "Acme"
    assert db.query(Task).one().organization == "Acme"

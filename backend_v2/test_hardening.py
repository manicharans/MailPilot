import base64
from email import message_from_bytes
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Email
from app.services import gmail_service


def test_access_key(monkeypatch):
    client = TestClient(app)
    monkeypatch.setenv("MAILPILOT_API_KEY", "test-key")
    assert client.get("/api/emails").status_code == 401
    assert client.get("/api/emails", headers={"X-API-Key": "test-key"}).status_code == 200
    assert client.get("/health").status_code == 200


def test_trashed_email_is_hidden():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    db.add(Email(id="hardening-test", trashed=True))
    db.commit()
    try:
        ids = [e["id"] for e in TestClient(app).get("/api/emails").json()]
        assert "hardening-test" not in ids
    finally:
        db.query(Email).filter(Email.id == "hardening-test").delete()
        db.commit()


def test_reply_is_threaded():
    service = MagicMock()
    messages = service.users.return_value.messages.return_value
    messages.get.return_value.execute.return_value = {"threadId": "T1", "payload": {"headers": [
        {"name": "Message-ID", "value": "<a@x>"}, {"name": "Subject", "value": "Hello"}]}}
    messages.send.return_value.execute.return_value = {"id": "2", "threadId": "T1"}
    with patch.object(gmail_service, "get_gmail_service", return_value=service):
        gmail_service.send_email("a@b.com", "Re: Hello", "ok", reply_to_id="1")
    sent = messages.send.call_args.kwargs["body"]
    mail = message_from_bytes(base64.urlsafe_b64decode(sent["raw"]))
    assert sent["threadId"] == "T1" and mail["In-Reply-To"] == "<a@x>"


from datetime import datetime

from sqlalchemy import (
    Integer,
    ForeignKey,
    Column,
    String,
    Text,
    Boolean,
    JSON,
    DateTime
)

from .database import Base


class Email(Base):
    __tablename__ = "emails"

    id = Column(String, primary_key=True, index=True)
    thread_id = Column(String, nullable=True)

    sender = Column(String, nullable=True)
    reply_to = Column(String, nullable=True)
    subject = Column(String, nullable=True)
    email_date = Column(String, nullable=True)
    snippet = Column(Text, nullable=True)
    body = Column(Text, nullable=True)

    category = Column(String, nullable=True)
    priority = Column(String, nullable=True)
    summary = Column(Text, nullable=True)

    action_items = Column(JSON, default=list)
    deadlines = Column(JSON, default=list)
    scheduled_events = Column(JSON, default=list)
    historical_dates = Column(JSON, default=list)
    context = Column(JSON, nullable=True)

    reply_required = Column(Boolean, default=False)
    is_read = Column(Boolean, default=False, nullable=False)

    starred = Column(Boolean, default=False)
    archived = Column(Boolean, default=False)
    completed = Column(Boolean, default=False)
    trashed = Column(Boolean, default=False)
    deleted = Column(Boolean, default=False)


class EmailSendAttempt(Base):
    __tablename__ = "email_send_attempts"

    # Unique request ID prevents processing the same request twice.
    request_id = Column(String, primary_key=True, index=True)

    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)

    # pending, sent, unknown, or failed
    status = Column(String, nullable=False, default="pending")

    gmail_message_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class SyncState(Base):
    __tablename__ = "sync_state"

    id = Column(String, primary_key=True, default="gmail")
    history_id = Column(String, nullable=True)
    last_synced_at = Column(DateTime, nullable=True)

    recovery_page_token = Column(String, nullable=True)
    recovery_history_id = Column(String, nullable=True)
    recovery_in_progress = Column(Boolean, default=False)
    
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)

    status = Column(
        String,
        default="pending",
        nullable=False
    )

    source_email_id = Column(
        String,
        ForeignKey("emails.id"),
        nullable=False
    )

    completed_by_email_id = Column(
        String,
        ForeignKey("emails.id"),
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    task_type = Column(
        String,
        nullable=False,
        default="Other",
        server_default="Other"
    )

    organization = Column(String, nullable=True)

    opportunity = Column(String, nullable=True)

    context_type = Column(String, nullable=True)
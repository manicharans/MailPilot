
import re
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    EmailStr,
    model_validator
)


def redact_sensitive_content(content: Optional[str]) -> Optional[str]:
    """Redact common credentials and security codes."""

    if not content:
        return content

    patterns = [
        r"(?i)\b(password|passwd|passcode|username|user\s*name|login\s*id)\s*[:=]\s*[^\s,;]+",
        r"(?i)\b(otp|verification\s*code|security\s*code|access\s*code|one[- ]time\s*password)\s*[:=]?\s*[A-Z0-9-]+",
        r"(?i)\b(api\s*key|access\s*token|secret\s*key)\s*[:=]\s*[^\s,;]+"
    ]

    for pattern in patterns:
        content = re.sub(pattern, "[REDACTED]", content)

    sensitive_line = re.compile(
        r"(?i)^\s*(password|passwd|passcode|username|user\s*name|login\s*id|otp|verification\s*code|security\s*code)\s*[:=]"
    )

    lines = content.splitlines()
    safe_lines = []

    for line in lines:
        if sensitive_line.search(line):
            safe_lines.append("[REDACTED - sensitive information]")
        else:
            safe_lines.append(line)

    return "\n".join(safe_lines)


class EmailCreate(BaseModel):
    id: str
    thread_id: Optional[str] = None
    sender: Optional[str] = None
    reply_to: Optional[str] = None
    subject: Optional[str] = None
    email_date: Optional[str] = None
    snippet: Optional[str] = None
    body: Optional[str] = None

    category: Optional[str] = None
    priority: Optional[str] = None
    summary: Optional[str] = None

    action_items: list[str] = Field(default_factory=list)
    deadlines: list[str] = Field(default_factory=list)
    scheduled_events: list[str] = Field(default_factory=list)
    historical_dates: list[str] = Field(default_factory=list)

    reply_required: bool = False


class EmailResponse(EmailCreate):
    starred: bool
    archived: bool
    completed: bool
    is_read: bool = False

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("body", "snippet")
    def serialize_sensitive_fields(self, value: Optional[str]):
        return redact_sensitive_content(value)

class EmailActionUpdate(BaseModel):
    starred: Optional[bool] = None
    archived: Optional[bool] = None
    completed: Optional[bool] = None
    is_read: Optional[bool] = None


class SendEmailRequest(BaseModel):
    email_id: str = Field(min_length=1)
    request_id: str = Field(min_length=36, max_length=36)
    recipient: EmailStr
    subject: str = Field(min_length=1, max_length=250)
    body: str = Field(min_length=1, max_length=50000)
    approved: bool = False

    @model_validator(mode="after")
    def validate_request(self):
        if not self.approved:
            raise ValueError(
                "Explicit approval is required before sending."
            )

        if not self.subject.strip():
            raise ValueError("Subject cannot be empty.")

        if not self.body.strip():
            raise ValueError("Email body cannot be empty.")

        try:
            import uuid
            uuid.UUID(self.request_id)
        except ValueError:
            raise ValueError("request_id must be a valid UUID.")

        return self

class TaskResponse(BaseModel):
    id: int
    title: str
    status: str
    source_email_id: str
    completed_by_email_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
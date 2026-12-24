from google.auth.exceptions import RefreshError
import time
import random

from googleapiclient.errors import HttpError
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

import base64
from email.message import EmailMessage

from email_reader import extract_email_details

def execute_with_retry(request, max_retries=5):
    for attempt in range(max_retries + 1):
        try:
            return request.execute()

        except HttpError as error:
            status = error.resp.status

            if status == 403:
                error_content = error.content.decode(
                    "utf-8",
                    errors="ignore"
                ).lower()

                if not any(term in error_content for term in (
                    "ratelimitexceeded",
                    "userratelimitexceeded",
                    "quotaexceeded"
                )):
                    raise

            elif status not in (429, 500, 502, 503, 504):
                raise

            if attempt == max_retries:
                raise

            delay = min(60, (2 ** attempt) + random.random())

            print(
                f"Gmail API temporary error: {status}. "
                f"Retrying in {delay:.1f} seconds..."
            )

            time.sleep(delay)

BASE_DIR = Path(__file__).resolve().parents[2]

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send"
]


def get_gmail_service():
    credentials = None

    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
        except RefreshError:
            credentials = None  # sign in again

    if not credentials or not credentials.valid:
        if not CREDENTIALS_FILE.exists():
            raise FileNotFoundError(
                f"OAuth credentials not found: {CREDENTIALS_FILE}"
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )

        credentials = flow.run_local_server(
            port=0,
            access_type="offline",
            prompt="consent"
        )

    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=credentials)

def set_gmail_archived(email_id: str, archived: bool):
    """Archive removes the Inbox label; restoring adds it back."""
    change = "removeLabelIds" if archived else "addLabelIds"
    return get_gmail_service().users().messages().modify(
        userId="me", id=email_id, body={change: ["INBOX"]}
    ).execute()


def mark_gmail_email_read(email_id: str):
    """Mark a Gmail message as read."""
    service = get_gmail_service()

    return service.users().messages().modify(
        userId="me",
        id=email_id,
        body={
            "removeLabelIds": ["UNREAD"]
        }
    ).execute()


def mark_gmail_email_unread(email_id: str):
    """Mark a Gmail message as unread."""
    service = get_gmail_service()

    return service.users().messages().modify(
        userId="me",
        id=email_id,
        body={
            "addLabelIds": ["UNREAD"]
        }
    ).execute()

def get_current_history_id():
    service = get_gmail_service()
    request = service.users().getProfile(userId="me")
    profile = execute_with_retry(request)
    return profile["historyId"]

def fetch_recent_emails(max_results=10):
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for message in messages:
        details = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        email_data = extract_email_details(details)

        emails.append({
            "id": email_data["id"],
            "thread_id": email_data["thread_id"],
            "sender": email_data["sender"],
            "reply_to": email_data["reply_to"],
            "subject": email_data["subject"],
            "email_date": email_data["date"],
            "snippet": email_data["snippet"],
            "body": email_data["body"]
        })

    return emails




def fetch_all_inbox_emails(max_results=25, page_token=None):
    service = get_gmail_service()

    request = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results,
        pageToken=page_token
    )

    results = execute_with_retry(request)

    messages = results.get("messages", [])
    emails = []

    for message in messages:
        request = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        )

        details = execute_with_retry(request)

        email_data = extract_email_details(details)

        emails.append({
            "id": email_data["id"],
            "thread_id": email_data["thread_id"],
            "sender": email_data["sender"],
            "reply_to": email_data["reply_to"],
            "subject": email_data["subject"],
            "email_date": email_data["date"],
            "snippet": email_data["snippet"],
            "body": email_data["body"],
            "label_ids": details.get("labelIds", [])
        })

    return {
        "emails": emails,
        "next_page_token": results.get("nextPageToken")
    }


def get_gmail_history(start_history_id):
    service = get_gmail_service()

    page_token = None
    message_ids = set()
    messages_deleted = set()
    labels_added = []
    labels_removed = []

    latest_history_id = start_history_id

    while True:
        request = service.users().history().list(
            userId="me",
            startHistoryId=start_history_id,
            historyTypes=[
                "messageAdded",
                "messageDeleted",
                "labelAdded",
                "labelRemoved"
            ],
            maxResults=100,
            pageToken=page_token
        )

        results = execute_with_retry(request)

        latest_history_id = results.get(
            "historyId",
            latest_history_id
        )

        for record in results.get("history", []):

            # Newly added messages
            for item in record.get("messagesAdded", []):
                message = item.get("message", {})
                if message.get("id"):
                    message_ids.add(message["id"])

            # Permanently deleted messages
            for item in record.get("messagesDeleted", []):
                message = item.get("message", {})
                if message.get("id"):
                    messages_deleted.add(message["id"])

            # Labels added
            for item in record.get("labelsAdded", []):
                message = item.get("message", {})
                if message.get("id"):
                    labels_added.append({
                        "message_id": message["id"],
                        "label_ids": item.get("labelIds", [])
                    })
                    message_ids.add(message["id"])

            # Labels removed
            for item in record.get("labelsRemoved", []):
                message = item.get("message", {})
                if message.get("id"):
                    labels_removed.append({
                        "message_id": message["id"],
                        "label_ids": item.get("labelIds", [])
                    })
                    message_ids.add(message["id"])

        page_token = results.get("nextPageToken")

        if not page_token:
            break

    emails = []

    for message_id in message_ids:
        request = service.users().messages().get(
            userId="me",
            id=message_id,
            format="full"
        )

        try:
            details = execute_with_retry(request)

        except HttpError as error:
            if error.resp.status == 404:
                continue
            raise

        email_data = extract_email_details(details)

        emails.append({
            "id": email_data["id"],
            "thread_id": email_data["thread_id"],
            "sender": email_data["sender"],
            "reply_to": email_data["reply_to"],
            "subject": email_data["subject"],
            "email_date": email_data["date"],
            "snippet": email_data["snippet"],
            "body": email_data["body"],
            "label_ids": details.get("labelIds", [])
        })

    return {
        "emails": emails,
        "messages_deleted": list(messages_deleted),
        "labels_added": labels_added,
        "labels_removed": labels_removed,
        "history_id": latest_history_id
    }

def send_email(to, subject, body, reply_to_id=None):
    service = get_gmail_service()

    message = EmailMessage()
    message["To"] = to
    message.set_content(body)
    payload = {}

    if reply_to_id:
        try:
            original = service.users().messages().get(
                userId="me", id=reply_to_id, format="metadata",
                metadataHeaders=["Message-ID", "References", "Subject"]
            ).execute()
        except Exception as error:
            if getattr(getattr(error, "resp", None), "status", None) != 404:
                raise
        else:
            headers = {h["name"].lower(): h["value"]
                       for h in original.get("payload", {}).get("headers", [])}
            message_id = headers.get("message-id")
            first = headers.get("subject", "")
            same = subject.lower().removeprefix("re:").strip()
            # Gmail only threads a reply whose subject still matches.
            if message_id and same == first.lower().removeprefix("re:").strip():
                message["In-Reply-To"] = message_id
                message["References"] = (
                    headers.get("references", "") + " " + message_id).strip()
                payload["threadId"] = original["threadId"]

    message["Subject"] = subject
    payload["raw"] = base64.urlsafe_b64encode(message.as_bytes()).decode()

    result = service.users().messages().send(userId="me", body=payload).execute()

    return {
        "message_id": result.get("id"),
        "thread_id": result.get("threadId"),
        "status": "sent"
    }

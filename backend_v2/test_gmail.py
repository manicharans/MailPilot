
from app.services.gmail_service import get_gmail_service
from email_reader import extract_email_details


def test_email_extraction():
    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=5
    ).execute()

    messages = results.get("messages", [])

    print("\n========== MAILPILOT EMAIL EXTRACTION TEST ==========\n")

    for index, message in enumerate(messages, start=1):

        full_message = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        email_data = extract_email_details(full_message)

        print(f"\nEMAIL {index}")
        print(f"Sender: {email_data['sender']}")
        print(f"Subject: {email_data['subject']}")
        print(f"Date: {email_data['date']}")
        print(f"Email ID: {email_data['id']}")

        print("\nBody preview:")
        print(email_data["body"][:500] or "No readable body found.")

        print("\n" + "=" * 60)


if __name__ == "__main__":
    test_email_extraction()

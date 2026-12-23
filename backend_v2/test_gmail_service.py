
from app.services.gmail_service import fetch_recent_emails


if __name__ == "__main__":
    emails = fetch_recent_emails(max_results=3)

    print(f"\nFetched {len(emails)} emails\n")

    for email in emails:
        print("-" * 50)
        print("ID:", email["id"])
        print("Sender:", email["sender"])
        print("Subject:", email["subject"])
        print("Date:", email["email_date"])
        print("Body:", email["body"][:200])

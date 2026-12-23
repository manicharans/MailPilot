
from app.services.gmail_service import get_gmail_service


def inspect_parts(part, level=0):
    indent = "  " * level

    print(
        f"{indent}MIME: {part.get('mimeType')}, "
        f"Filename: {part.get('filename')}, "
        f"Body size: {part.get('body', {}).get('size')}, "
        f"Attachment ID: "
        f"{part.get('body', {}).get('attachmentId')}"
    )

    for child in part.get("parts", []):
        inspect_parts(child, level + 1)


service = get_gmail_service()

results = service.users().messages().list(
    userId="me",
    labelIds=["INBOX"],
    maxResults=3
).execute()

for message in results.get("messages", []):
    details = service.users().messages().get(
        userId="me",
        id=message["id"],
        format="full"
    ).execute()

    subject = next(
        (
            h["value"]
            for h in details.get("payload", {}).get("headers", [])
            if h["name"].lower() == "subject"
        ),
        "No subject"
    )

    print("\nSUBJECT:", subject)
    inspect_parts(details.get("payload", {}))
    break

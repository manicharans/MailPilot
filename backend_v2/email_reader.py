
import base64
import re
from html import unescape



def decode_body(data):
    """Decode Gmail Base64URL message content."""

    if not data:
        return ""

    try:
        decoded = base64.urlsafe_b64decode(
            data + "=" * (-len(data) % 4)
        )
        return decoded.decode("utf-8", errors="replace")
    except Exception:
        return ""



def get_email_body(payload):
    """Extract clean text, preferring Gmail's plain-text version."""

    plain_parts = []
    html_parts = []

    def process_part(part):
        mime_type = part.get("mimeType", "").lower()
        body_data = part.get("body", {}).get("data")

        # Ignore attachments
        if part.get("filename"):
            return

        if body_data:
            content = decode_body(body_data)

            if mime_type == "text/plain":
                plain_parts.append(content)

            elif mime_type == "text/html":
                html_parts.append(content)

        for child in part.get("parts", []):
            process_part(child)

    process_part(payload)

    # Prefer plain text
    if plain_parts:
        return "\n".join(plain_parts).strip()

    # Fallback to HTML only when plain text is unavailable
    if html_parts:
        html = "\n".join(html_parts)

        # Remove CSS and JavaScript blocks
        html = re.sub(
            r"<(style|script)\b[^>]*>.*?</\1>",
            "",
            html,
            flags=re.IGNORECASE | re.DOTALL
        )

        html = re.sub(r"(?i)<br\s*/?>", "\n", html)
        html = re.sub(
            r"(?i)</(p|div|tr|h[1-6]|li)>",
            "\n",
            html
        )
        html = re.sub(r"<[^>]+>", " ", html)

        return unescape(html).strip()

    return ""





def extract_email_details(message):
    """Extract structured email details from Gmail API response."""

    payload = message.get("payload", {})
    headers = payload.get("headers", [])

    header_dict = {
        header["name"].lower(): header["value"]
        for header in headers
    }

    sender = header_dict.get("from", "")
    reply_to = header_dict.get("reply-to", "")

    return {
        "id": message.get("id"),
        "thread_id": message.get("threadId"),
        "sender": sender,
        "reply_to": reply_to,
        "subject": header_dict.get("subject", ""),
        "date": header_dict.get("date", ""),
        "body": get_email_body(payload),
        "snippet": message.get("snippet", "")
    }

"""Rewrite common date styles so the extractor can read them."""
import re

MONTH = (r"(?:January|February|March|April|May|June|July|August|September|"
         r"October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)")
DAY = (r"(?:today|tomorrow|(?:next\s+|this\s+)?(?:Monday|Tuesday|Wednesday|"
       r"Thursday|Friday|Saturday|Sunday))")


def normalize_dates(body: str) -> str:
    rules = [
        (r"\b(\d{1,2})(?:st|nd|rd|th)\b(?=[\s-]+(?:of\s+)?" + MONTH + r"\b)", r"\1"),
        (r"\b(\d{1,2})\s+of\s+(?=" + MONTH + r"\b)", r"\1 "),
        (r"\b(" + MONTH + r"\s+\d{1,2})(?:st|nd|rd|th)\b", r"\1"),
        (r"\b(\d{1,2})-(" + MONTH + r")-(\d{4})\b", r"\1 \2 \3"),
        (r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", r"\1/\2/\3"),
        (r"\b(Jan|Feb|Mar|Apr|Aug|Sept|Sep|Oct|Nov|Dec)\.(?=\s*\d)", r"\1"),
        (r"\b([ap])\.m\.?", r"\1m"),
        # "tomorrow 5 PM" or "20 Dec 2026, 5 PM" -> "... at 5 PM"
        (r"\b(" + DAY + r"|\d{4})(?:,\s*|\s+)(?=\d{1,2}(?::\d{2})?\s*[AP]M\b"
         r"(?!\s*(?:to|till|until|-)))", r"\1 at "),
    ]
    time = r"\d{1,2}(?::\d{2})?\s*[AP]M"
    rules += [
        # "today by 11:30 AM" and "11:30 AM today" -> "today at 11:30 AM"
        (r"\b(" + DAY + r")\s+(?:by|before)\s+(?=" + time + r")", r"by \1 at "),
        (r"\b(" + time + r")\s+(today|tomorrow)\b", r"\2 at \1"),
    ]
    def clock(match):
        hour, minute = int(match.group(2)), match.group(3)
        return (f"{match.group(1)} at {hour % 12 or 12}:{minute} "
                f"{'PM' if hour >= 12 else 'AM'}")

    # Bold markers in plain-text mail, then "28/12/2026 at 14:30:00".
    body = re.sub(r"\*+", "", body)
    body = re.sub(
        r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\d{1,2}\s+" + MONTH + r"\s+\d{4})"
        r"\s*(?:at|,)?\s+([01]?\d|2[0-3]):([0-5]\d)(?::[0-5]\d)?"
        r"(?!\d|:|\s*[AP]\.?M|\s*(?:to|till|until|-)\s)",
        clock, body, flags=re.IGNORECASE)

    for pattern, replacement in rules:
        body = re.sub(pattern, replacement, body, flags=re.IGNORECASE)
    return body

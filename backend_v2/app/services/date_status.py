"""Work out whether a stored date string is upcoming, ongoing or historical."""
import re
from datetime import datetime, time
from email.utils import parsedate_to_datetime

DATE = r"(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s+[A-Za-z]{3,9}\.?\s+\d{4})"
CLOCK = r"(\d{1,2}:\d{2}\s*(?:[AP]M)?|\d{1,2}\s*[AP]M)"


def _date(text):
    text = re.sub(r"\s+", " ", text.replace(".", "")).strip()
    text = re.sub(r"\bSept\b", "Sep", text, flags=re.I)
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def _clock(text):
    text = text.replace(" ", "").upper()
    for fmt in ("%I:%M%p", "%I%p", "%H:%M"):
        try:
            return datetime.strptime(text, fmt).time()
        except ValueError:
            pass
    return None


def classify_date_text(text, now=None):
    now = now or datetime.now()
    text = text or ""
    dates = list(re.finditer(DATE, text))
    if not dates:
        return "unknown"

    first = _date(dates[0].group(1))
    last = _date(dates[-1].group(1))
    if not first or not last:
        return "unknown"

    rest = re.sub(DATE, " ", text)
    times = [t for t in (_clock(m) for m in re.findall(CLOCK, rest, re.I)) if t]

    if not times:
        # Date only: valid for the whole day.
        if now.date() > last:
            return "historical"
        return "ongoing" if len(dates) > 1 and now.date() >= first else "upcoming"

    start = datetime.combine(first, times[0])
    end = datetime.combine(last, times[-1] if len(times) > 1 or len(dates) == 1 else time.max)
    if now > end:
        return "historical"
    return "ongoing" if len(times) > 1 and now >= start else "upcoming"


def email_sent_at(email_date):
    """Parse the Gmail Date header into local time, or None."""
    try:
        sent = parsedate_to_datetime(email_date)
    except (TypeError, ValueError, IndexError):
        return None
    if sent.tzinfo:
        sent = sent.astimezone().replace(tzinfo=None)
    return sent

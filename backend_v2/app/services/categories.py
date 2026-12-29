"""Move emails out of the catch-all "Work" category using clear signals."""
import re

from app.services.priority import is_high_priority

# Add a sender domain here to treat its mail as "AI & Apps".
APP_SENDERS = re.compile(
    r"@(?:[\w-]+\.)*(openai\.com|claude\.com|anthropic\.com|youtube\.com|"
    r"canva\.com|make\.com|paperpal\.com)\b", re.I)
OPPORTUNITY_SENDERS = re.compile(r"@[\w.-]*(jobalert|jobs\.|careers?\.)", re.I)
OPPORTUNITY_SUBJECT = re.compile(
    r"\b(jobs?|vacanc\w+|recruitment|hiring|internship|apprentice\w*|"
    r"fellowship|trainee|job openings?)\b", re.I)


def categorize(sender, subject, body, category) -> str:
    sender, subject = sender or "", subject or ""
    if APP_SENDERS.search(sender):
        return "AI & Apps"
    # Interviews, assessments and VIT placement mail.
    if is_high_priority(sender, subject, body, category):
        return "Placement"
    if OPPORTUNITY_SENDERS.search(sender) or OPPORTUNITY_SUBJECT.search(subject):
        return "Opportunities"
    return category or "Other"

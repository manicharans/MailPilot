"""Decide whether an email is marketing, so it should not create tasks."""
import re

# Anything that looks like a job, interview or deadline is always kept.
KEEP_SUBJECT = re.compile(
    r"\b(interview|placement|recruitment|vacanc\w+|assessment|shortlist\w*|"
    r"jobs?|internship|trainee|apprentice\w*|application|deadline|last date|drive|exam)\b", re.I)
KEEP_BODY = re.compile(
    r"\b(your application|you (have been|are) shortlisted|interview (is )?"
    r"scheduled|invit\w+ (you )?(to|for) (an )?interview|placement drive)\b", re.I)


def is_promotional(email) -> bool:
    subject, body = email.subject or "", email.body or ""
    if email.deadlines:
        return False
    if KEEP_SUBJECT.search(subject) or KEEP_BODY.search(body):
        return False
    return email.category == "Promotion" or "unsubscribe" in body.lower()

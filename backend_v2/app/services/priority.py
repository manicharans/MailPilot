"""Interviews, test assessments and VIT placement activity are High priority."""
import re

INTERVIEW_SUBJECT = re.compile(r"\binterview\b", re.I)
INTERVIEW_BODY = re.compile(
    r"\binvit\w+\b[^.\n]{0,60}\binterview\b|"
    r"\binterview\s+(invitation|is\s+scheduled|has\s+been\s+scheduled|slot|link)\b|"
    r"\bshortlisted\s+for\b[^.\n]{0,60}\binterview\b", re.I)
ASSESSMENT_SUBJECT = re.compile(
    r"\bassessments?\b|\b(online|aptitude|coding|technical)\s+test\b|"
    r"\btest\s+(invitation|invite|link)\b", re.I)
ASSESSMENT_BODY = re.compile(
    r"\binvit\w+\b[^.\n]{0,80}\b(assessment|(online|aptitude|coding)\s+test)\b|"
    r"\b(aptitude|online|coding)\s+(assessment|test)\b[^.\n]{0,60}"
    r"\b(scheduled|link|today|tomorrow|on\s+\d)", re.I)
PLACEMENT = re.compile(
    r"\b(placement|recruitment|drive|interview|assessment|shortlist\w*|"
    r"internship|registration|eligible)\b", re.I)
VIT = re.compile(r"@(?:[\w-]+\.)*(?:vit|vitstudent)\.ac\.in\b", re.I)


def is_high_priority(sender, subject, body, category) -> bool:
    sender, subject, body = sender or "", subject or "", body or ""
    if VIT.search(sender):
        # The placement cell, or any VIT mail about placement activity.
        return "cdc" in sender.lower() or bool(PLACEMENT.search(f"{subject} {body}"))
    if category == "Promotion":
        return False
    return any((
        INTERVIEW_SUBJECT.search(subject), INTERVIEW_BODY.search(body),
        ASSESSMENT_SUBJECT.search(subject), ASSESSMENT_BODY.search(body),
    ))

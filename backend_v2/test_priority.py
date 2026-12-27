from app.services.priority import is_high_priority


def test_priority():
    cdc = "VIT <noreply.cdcinfo@vitstudent.ac.in>"
    assert is_high_priority(cdc, "You're Eligible", "", "Work")
    assert is_high_priority("a@mercer.com", "Invitation for Online Interview", "", "Work")
    assert is_high_priority("hr@x.com", "Next step", "You have been invited for an Online interview.", "Work")
    assert not is_high_priority("a@openai.com", "Prepare for a job interview", "", "Promotion")
    assert not is_high_priority("friend@vitstudent.ac.in", "Lunch?", "Free today?", "Personal")
    assert not is_high_priority("jobs@x.com", "Job alert", "Selection is by interview.", "Work")


def test_new_emails_get_high_priority():
    import json
    from unittest.mock import MagicMock, patch
    from app.services import ai_service

    reply = MagicMock()
    reply.json.return_value = {"choices": [{"message": {"content": json.dumps(
        {"category": "Work", "priority": "Medium", "summary": "x"})}}]}
    with patch.object(ai_service.httpx, "post", return_value=reply):
        result = ai_service.analyze_email(
            "a@mercer.com", "Invitation for Online Interview", "Please join.")
    assert result["priority"] == "High"


def test_assessments_are_high():
    dhl = "ams-notifications@merittrac.com"
    assert is_high_priority(dhl, "Invite For Assessment - DHL_ITS_Cognitive", "", "Work")
    assert is_high_priority("hr@x.com", "Next step", "You are invited to take an online test.", "Work")
    assert is_high_priority("hr@x.com", "Reminder", "Your aptitude assessment is tomorrow.", "Work")
    assert not is_high_priority("a@x.com", "Free assessment of your resume", "", "Promotion")
    assert not is_high_priority("a@x.com", "Weekly update", "We test new features.", "Work")

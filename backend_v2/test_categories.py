from app.services.categories import categorize


def test_categories():
    assert categorize("ChatGPT <a@email.openai.com>", "Prepare for a job interview", "", "Work") == "AI & Apps"
    assert categorize("a@youtube.com", "New videos", "", "Work") == "AI & Apps"
    assert categorize("noreply.cdcinfo@vitstudent.ac.in", "Eligible", "", "Work") == "Placement"
    assert categorize("a@merittrac.com", "Invite For Assessment", "", "Work") == "Placement"
    assert categorize("a@jobalertshub.com", "BARC Notification", "", "Work") == "Opportunities"
    assert categorize("hr@x.com", "BHEL Trainee Recruitment", "", "Work") == "Opportunities"
    assert categorize("boss@x.com", "Meeting notes", "", "Work") == "Work"

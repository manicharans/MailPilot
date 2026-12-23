from app.models import Email
from app.services.promotions import is_promotional


def test_promotions():
    def mail(subject, body="Unsubscribe", category="Work", deadlines=None):
        return Email(subject=subject, body=body, category=category,
                     deadlines=deadlines or [], scheduled_events=[])

    assert is_promotional(mail("4 new image styles to try"))
    assert not is_promotional(mail("BHEL Engineer Trainee Notification"))
    assert not is_promotional(mail("DRDO Apprentice Notification"))
    assert is_promotional(mail("Big sale", body="", category="Promotion"))
    assert not is_promotional(mail("BARC Job Notification"))
    assert not is_promotional(mail("Next steps", "Your application. Unsubscribe"))
    assert not is_promotional(mail("Offer", deadlines=["02 Dec 2026"]))
    assert not is_promotional(mail("Project update", body="See attached"))

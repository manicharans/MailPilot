from app.database import SessionLocal
from app.models import Email

db = SessionLocal()

try:
    dummy = db.query(Email).filter(
        Email.id == "string"
    ).first()

    if dummy:
        db.delete(dummy)
        db.commit()
        print("Dummy Swagger record deleted.")
    else:
        print("Dummy record not found.")

finally:
    db.close()
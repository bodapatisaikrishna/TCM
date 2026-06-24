from sqlalchemy.orm import Session
from application.models import models, schemas
from datetime import datetime

def create_feedback(db: Session, feedback: schemas.FeedbackCreate):
    db_feedback = models.Feedback(
        session_id=feedback.session_id,
        is_accurate=feedback.is_accurate,
        correction_text=feedback.correction_text,
        created_at=datetime.utcnow()
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

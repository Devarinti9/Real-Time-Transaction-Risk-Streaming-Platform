from sqlalchemy.orm import Session
from app.models import AuditEvent

def record(db: Session, *, action: str, entity_type: str, entity_id: str, detail: dict):
    event = AuditEvent(action=action, entity_type=entity_type, entity_id=entity_id, detail=detail)
    db.add(event)
    db.commit()
    return event

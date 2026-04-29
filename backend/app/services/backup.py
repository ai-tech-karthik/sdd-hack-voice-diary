import json
import os
from datetime import datetime
from app.database import SessionLocal
from app.models import Session, DiaryEntry, SessionEntity, Entity, DomainScore


def write_session_backup(session_id: str) -> None:
    """Write a JSON backup of the full session to ./data/backups/{session_id}.json"""
    backup_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "backups")
    os.makedirs(backup_dir, exist_ok=True)

    db = SessionLocal()
    try:
        session = db.query(Session).filter(Session.id == session_id).first()
        if not session:
            return

        diary_entry = db.query(DiaryEntry).filter(DiaryEntry.session_id == session_id).first()

        session_entities = (
            db.query(SessionEntity, Entity)
            .join(Entity, SessionEntity.entity_id == Entity.id)
            .filter(SessionEntity.session_id == session_id)
            .all()
        )

        domain_scores = db.query(DomainScore).filter(DomainScore.session_id == session_id).all()

        backup = {
            "session_id": session_id,
            "backed_up_at": datetime.utcnow().isoformat(),
            "session": {
                "started_at": session.started_at.isoformat() if session.started_at else None,
                "ended_at": session.ended_at.isoformat() if session.ended_at else None,
                "status": session.status,
            },
            "transcript": json.loads(session.transcript) if session.transcript else [],
            "diary_entry": {
                "content": diary_entry.content if diary_entry else None,
                "is_fallback": diary_entry.is_fallback if diary_entry else False,
            } if diary_entry else None,
            "entities": [
                {
                    "entity_id": entity.id,
                    "label": entity.label,
                    "type": entity.type,
                    "sentiment_score": se.sentiment_score,
                    "domain": se.domain,
                }
                for se, entity in session_entities
            ],
            "domain_scores": [
                {"domain": ds.domain, "score": ds.score}
                for ds in domain_scores
            ],
        }

        backup_path = os.path.join(backup_dir, f"{session_id}.json")
        with open(backup_path, "w") as f:
            json.dump(backup, f, indent=2)
    finally:
        db.close()

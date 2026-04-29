import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session as DBSession
from app.models import UserProfile, Session, DiaryEntry, Entity, Person, SessionEntity, DomainScore
from app.database import SessionLocal


def build_session_context(db: DBSession) -> dict:
    """Build the context dict for GET /sessions/context."""
    profile = db.query(UserProfile).first()
    if not profile:
        return {"is_first_run": True}

    last_session = (
        db.query(Session)
        .filter(Session.status == "complete")
        .order_by(Session.ended_at.desc())
        .first()
    )

    yesterday_followups = None
    if last_session:
        yesterday_followups = last_session.next_session_notification

    people_rows = (
        db.query(Person, Entity)
        .join(Entity, Person.entity_id == Entity.id)
        .all()
    )
    known_people = [
        {"name": entity.label, "relationship": person.relationship_label}
        for person, entity in people_rows
        if person.relationship_label
    ]

    return {
        "is_first_run": False,
        "user_name": profile.name,
        "agent_name": profile.agent_name or "Aria",
        "yesterday_followups": yesterday_followups,
        "known_people": known_people,
        "conversation_duration_min": profile.conversation_duration_min or 15,
        "prayer_duration_min": profile.prayer_duration_min or 5,
    }


def get_graph_data(db: DBSession) -> dict:
    """Build persona graph data — last 30 days, max 15 nodes."""
    cutoff = datetime.utcnow() - timedelta(days=30)

    profile = db.query(UserProfile).first()
    user_label = profile.name if profile and profile.name else "You"

    # Get entities from recent sessions
    recent_session_entities = (
        db.query(SessionEntity, Entity, Session)
        .join(Entity, SessionEntity.entity_id == Entity.id)
        .join(Session, SessionEntity.session_id == Session.id)
        .filter(Session.started_at >= cutoff)
        .order_by(Entity.first_seen_at.desc())
        .all()
    )

    # Collect unique entities (cap at 14 non-user nodes → 15 total with user)
    seen_entity_ids = set()
    entity_list = []
    for se, entity, session in recent_session_entities:
        if entity.id not in seen_entity_ids:
            seen_entity_ids.add(entity.id)
            entity_list.append((se, entity))
        if len(entity_list) >= 14:
            break

    nodes = [{"id": "user", "label": user_label, "type": "user"}]
    links = []

    for se, entity in entity_list:
        node_id = f"e_{entity.id[:8]}"
        nodes.append({"id": node_id, "label": entity.label, "type": entity.type})

        # Get relationship label for people
        label = "related"
        if entity.type == "person":
            person = db.query(Person).filter(Person.entity_id == entity.id).first()
            if person and person.relationship_label:
                label = person.relationship_label
        elif entity.type == "domain":
            label = "domain"
        elif entity.type == "sentiment":
            label = "felt"
        elif entity.type == "event":
            label = "experienced"

        links.append({
            "source": "user",
            "target": node_id,
            "label": label,
            "score": se.sentiment_score,
        })

    return {"nodes": nodes, "links": links}

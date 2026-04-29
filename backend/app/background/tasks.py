import uuid
import json
import logging
from datetime import datetime
from app.database import SessionLocal
from app.models import Session, DiaryEntry, Entity, Person, SessionEntity, DomainScore, Summary, UserProfile
from app.services.claude import synthesize_diary, extract_persona, generate_summary
from app.services.backup import write_session_backup

logger = logging.getLogger(__name__)


def post_session_processing(session_id: str) -> None:
    """Orchestrate all post-session background jobs."""
    db = SessionLocal()
    try:
        # Step 1: Fetch transcript
        session = db.query(Session).filter(Session.id == session_id).first()
        if not session or not session.transcript:
            logger.error(f"Session {session_id} not found or has no transcript")
            return

        transcript = json.loads(session.transcript)
        profile = db.query(UserProfile).first()
        user_name = profile.name if profile and profile.name else "User"

        # Step 2: Synthesize diary entry
        diary_text = None
        for attempt in range(3):
            try:
                diary_text = synthesize_diary(transcript, user_name)
                break
            except Exception as e:
                logger.warning(f"Diary synthesis attempt {attempt+1} failed: {e}")

        diary_entry = DiaryEntry(
            id=str(uuid.uuid4()),
            session_id=session_id,
        )

        if diary_text:
            diary_entry.content = diary_text
            diary_entry.is_fallback = False
            session.diary_synthesis_status = "complete"
        else:
            # Fallback: save raw transcript
            diary_entry.raw_transcript_fallback = session.transcript
            diary_entry.is_fallback = True
            session.diary_synthesis_status = "failed"
            session.next_session_notification = (
                "I had a small issue saving yesterday's diary entry — your transcript was preserved safely."
            )

        db.add(diary_entry)
        db.commit()

        # Step 3: Extract persona
        persona_data = None
        if diary_text:
            for attempt in range(3):
                try:
                    persona_data = extract_persona(diary_text)
                    break
                except Exception as e:
                    logger.warning(f"Persona extraction attempt {attempt+1} failed: {e}")

            if not persona_data:
                session.extraction_status = "failed"
                if not session.next_session_notification:
                    session.next_session_notification = (
                        "I had a small issue processing yesterday's session data — the diary entry was saved."
                    )
                db.commit()

        # Step 4: Write entities to DB
        if persona_data:
            _write_entities(db, session_id, persona_data)
            session.extraction_status = "complete"
            db.commit()

        # Step 5 & 6: Generate and upsert summaries
        try:
            _regenerate_summaries(db)
        except Exception as e:
            logger.warning(f"Summary generation failed: {e}")

        # Step 7: Write backup
        try:
            db.close()  # Close before backup opens its own session
            write_session_backup(session_id)
            return
        except Exception as e:
            logger.warning(f"Backup write failed: {e}")
    except Exception as e:
        logger.error(f"post_session_processing failed for {session_id}: {e}")
    finally:
        try:
            db.close()
        except Exception:
            pass


def _write_entities(db, session_id: str, persona_data: dict) -> None:
    """Persist extracted entities and domain scores to the DB."""
    # People
    for person_data in persona_data.get("people", []):
        name = person_data.get("name", "").strip()
        if not name:
            continue

        # Find or create entity
        entity = db.query(Entity).filter(Entity.label == name, Entity.type == "person").first()
        if not entity:
            entity = Entity(id=str(uuid.uuid4()), type="person", label=name)
            db.add(entity)
            db.flush()

        # Find or create person record
        person_rec = db.query(Person).filter(Person.entity_id == entity.id).first()
        if not person_rec:
            person_rec = Person(
                id=str(uuid.uuid4()),
                entity_id=entity.id,
                relationship_label=person_data.get("relationship_label"),
            )
            db.add(person_rec)
        elif person_data.get("relationship_label") and not person_rec.relationship_label:
            person_rec.relationship_label = person_data["relationship_label"]

        # Session entity link
        existing_se = db.query(SessionEntity).filter(
            SessionEntity.session_id == session_id,
            SessionEntity.entity_id == entity.id,
        ).first()
        if not existing_se:
            db.add(SessionEntity(session_id=session_id, entity_id=entity.id, sentiment_score=0))

    # Events
    for event_data in persona_data.get("events", []):
        label = event_data.get("label", "").strip()
        if not label:
            continue
        entity = db.query(Entity).filter(Entity.label == label, Entity.type == "event").first()
        if not entity:
            entity = Entity(id=str(uuid.uuid4()), type="event", label=label)
            db.add(entity)
            db.flush()
        existing_se = db.query(SessionEntity).filter(
            SessionEntity.session_id == session_id,
            SessionEntity.entity_id == entity.id,
        ).first()
        if not existing_se:
            db.add(SessionEntity(session_id=session_id, entity_id=entity.id))

    # Sentiments
    for sentiment_data in persona_data.get("sentiments", []):
        label = sentiment_data.get("label", "").strip()
        score = sentiment_data.get("score", 0)
        if not label:
            continue
        entity = db.query(Entity).filter(Entity.label == label, Entity.type == "sentiment").first()
        if not entity:
            entity = Entity(id=str(uuid.uuid4()), type="sentiment", label=label)
            db.add(entity)
            db.flush()
        existing_se = db.query(SessionEntity).filter(
            SessionEntity.session_id == session_id,
            SessionEntity.entity_id == entity.id,
        ).first()
        if not existing_se:
            db.add(SessionEntity(session_id=session_id, entity_id=entity.id, sentiment_score=score))

    # Domain scores
    domain_scores_data = persona_data.get("domain_scores", {})
    for domain, score in domain_scores_data.items():
        if score is None:
            continue

        # Domain entity
        entity = db.query(Entity).filter(Entity.label == domain, Entity.type == "domain").first()
        if not entity:
            entity = Entity(id=str(uuid.uuid4()), type="domain", label=domain)
            db.add(entity)
            db.flush()
        existing_se = db.query(SessionEntity).filter(
            SessionEntity.session_id == session_id,
            SessionEntity.entity_id == entity.id,
        ).first()
        if not existing_se:
            db.add(SessionEntity(session_id=session_id, entity_id=entity.id, domain=domain, sentiment_score=score))

        # DomainScore row
        db.add(DomainScore(session_id=session_id, domain=domain, score=score))

    db.commit()

    # Store follow-up items in session
    follow_up_items = persona_data.get("follow_up_items", [])
    if follow_up_items:
        session_obj = db.query(Session).filter(Session.id == session_id).first()
        if session_obj and not session_obj.next_session_notification:
            session_obj.next_session_notification = "; ".join(follow_up_items[:3])
            db.commit()


def _regenerate_summaries(db) -> None:
    """Regenerate week and month summaries."""
    from datetime import timedelta

    for period in ["week", "month"]:
        days = 7 if period == "week" else 30
        cutoff = datetime.utcnow() - timedelta(days=days)

        sessions = (
            db.query(Session)
            .filter(Session.status == "complete", Session.ended_at >= cutoff)
            .all()
        )

        if not sessions:
            continue

        domain_scores: dict = {"work": [], "family": [], "friends": []}
        people_set = set()
        events_set = set()

        for session in sessions:
            ds_rows = db.query(DomainScore).filter(DomainScore.session_id == session.id).all()
            for ds in ds_rows:
                if ds.domain in domain_scores:
                    domain_scores[ds.domain].append(ds.score)

            ses_entities = (
                db.query(SessionEntity, Entity)
                .join(Entity, SessionEntity.entity_id == Entity.id)
                .filter(SessionEntity.session_id == session.id)
                .all()
            )
            for se, entity in ses_entities:
                if entity.type == "person":
                    people_set.add(entity.label)
                elif entity.type == "event":
                    events_set.add(entity.label)

        sessions_data = {
            "session_count": len(sessions),
            "people": list(people_set),
            "events": list(events_set),
            "domain_scores": domain_scores,
            "followups_resolved": 0,
        }

        content = generate_summary(period, sessions_data)

        existing = db.query(Summary).filter(Summary.period_type == period).first()
        if existing:
            existing.content = content
            existing.generated_at = datetime.utcnow()
            existing.period_start = cutoff
            existing.period_end = datetime.utcnow()
        else:
            db.add(Summary(
                period_type=period,
                period_start=cutoff,
                period_end=datetime.utcnow(),
                content=content,
            ))
        db.commit()

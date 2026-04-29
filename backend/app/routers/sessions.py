import uuid
import json
import os
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import UserProfile, Session as SessionModel, DiaryEntry, Person, Entity
from app.schemas import SessionContext, KnownPerson, StartSessionResponse, CompleteSessionRequest, CompleteSessionResponse
from app.services.elevenlabs import generate_signed_url

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("/context", response_model=SessionContext)
def get_session_context(db: Session = Depends(get_db)):
    profile = db.query(UserProfile).first()

    if not profile:
        return SessionContext(is_first_run=True)

    # Get last completed session's follow-up items
    last_session = (
        db.query(SessionModel)
        .filter(SessionModel.status == "complete")
        .order_by(SessionModel.ended_at.desc())
        .first()
    )

    yesterday_followups = None
    failed_job_notification = None
    if last_session:
        yesterday_followups = last_session.next_session_notification
        # Check if last session had failed jobs (use next_session_notification for failure messages too)
        if last_session.diary_synthesis_status == "failed" or last_session.extraction_status == "failed":
            failed_job_notification = last_session.next_session_notification

    # Get known people
    people_entities = (
        db.query(Person, Entity)
        .join(Entity, Person.entity_id == Entity.id)
        .all()
    )
    known_people = [
        KnownPerson(name=entity.label, relationship=person.relationship_label or "")
        for person, entity in people_entities
        if person.relationship_label
    ]

    return SessionContext(
        is_first_run=False,
        user_name=profile.name,
        agent_name=profile.agent_name or "Aria",
        yesterday_followups=yesterday_followups,
        known_people=known_people,
        conversation_duration_min=profile.conversation_duration_min or 15,
        prayer_duration_min=profile.prayer_duration_min or 5,
        failed_job_notification=failed_job_notification,
    )


@router.post("/start", response_model=StartSessionResponse)
def start_session(db: Session = Depends(get_db)):
    agent_id = os.getenv("ELEVENLABS_AGENT_ID", "")

    try:
        signed_url = generate_signed_url(agent_id) if agent_id else "no-agent-id-configured"
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Failed to generate signed URL: {str(e)}")

    session = SessionModel(
        id=str(uuid.uuid4()),
        status="active",
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return StartSessionResponse(session_id=session.id, signed_url=signed_url)


@router.post("/{session_id}/complete", response_model=CompleteSessionResponse)
def complete_session(
    session_id: str,
    request: CompleteSessionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    from datetime import datetime
    session.transcript = json.dumps(request.transcript)
    session.status = "complete"
    session.ended_at = datetime.utcnow()
    db.commit()

    # Import here to avoid circular imports at module load time
    from app.background.tasks import post_session_processing
    background_tasks.add_task(post_session_processing, session_id)

    return CompleteSessionResponse(status="ok")

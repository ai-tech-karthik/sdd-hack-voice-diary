from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import UserProfile
from app.schemas import UserSettings, UpdateSettingsRequest
from datetime import datetime

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=UserSettings)
def get_settings(db: Session = Depends(get_db)):
    profile = db.query(UserProfile).first()
    if not profile:
        return UserSettings()
    return UserSettings(
        agent_name=profile.agent_name,
        conversation_duration_min=profile.conversation_duration_min or 15,
        prayer_duration_min=profile.prayer_duration_min or 5,
        pin_hash=profile.pin_hash,
    )


@router.put("", response_model=UserSettings)
def update_settings(request: UpdateSettingsRequest, db: Session = Depends(get_db)):
    profile = db.query(UserProfile).first()
    if not profile:
        profile = UserProfile(id=1)
        db.add(profile)

    if request.agent_name is not None:
        profile.agent_name = request.agent_name
    if request.conversation_duration_min is not None:
        profile.conversation_duration_min = request.conversation_duration_min
    if request.prayer_duration_min is not None:
        profile.prayer_duration_min = request.prayer_duration_min

    profile.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(profile)
    return UserSettings(
        agent_name=profile.agent_name,
        conversation_duration_min=profile.conversation_duration_min or 15,
        prayer_duration_min=profile.prayer_duration_min or 5,
        pin_hash=profile.pin_hash,
    )

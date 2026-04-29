import hashlib
import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import UserProfile
from app.schemas import SetPinRequest, SetPinResponse, VerifyPinRequest, VerifyPinResponse

router = APIRouter(prefix="/admin", tags=["admin"])


def _hash_pin(salt: str, pin: str) -> str:
    return hashlib.sha256(f"{salt}{pin}".encode()).hexdigest()


@router.post("/set-pin", response_model=SetPinResponse)
def set_pin(request: SetPinRequest, db: Session = Depends(get_db)):
    profile = db.query(UserProfile).first()
    if not profile:
        profile = UserProfile(id=1)
        db.add(profile)

    if profile.pin_hash is not None:
        raise HTTPException(status_code=409, detail="PIN already set")

    salt = os.urandom(16).hex()
    profile.pin_salt = salt
    profile.pin_hash = _hash_pin(salt, request.pin)
    db.commit()
    return SetPinResponse(success=True)


@router.post("/verify-pin", response_model=VerifyPinResponse)
def verify_pin(request: VerifyPinRequest, db: Session = Depends(get_db)):
    profile = db.query(UserProfile).first()
    if not profile or not profile.pin_hash or not profile.pin_salt:
        return VerifyPinResponse(success=False)

    hashed = _hash_pin(profile.pin_salt, request.pin)
    return VerifyPinResponse(success=(hashed == profile.pin_hash))

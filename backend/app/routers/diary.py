from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import DiaryEntry
from app.schemas import DiaryEntryListItem, DiaryEntryDetail

router = APIRouter(prefix="/diary", tags=["diary"])


@router.get("/entries")
def get_entries(db: Session = Depends(get_db)):
    entries = (
        db.query(DiaryEntry)
        .order_by(DiaryEntry.created_at.desc())
        .all()
    )
    result = []
    for i, entry in enumerate(entries):
        dt = entry.created_at
        result.append({
            "id": entry.id,
            "sequence_number": len(entries) - i,
            "date": dt.strftime("%Y-%m-%d") if dt else "",
            "timestamp": dt.strftime("%H:%M") if dt else "",
        })
    return result


@router.get("/entries/{entry_id}")
def get_entry(entry_id: str, db: Session = Depends(get_db)):
    entry = db.query(DiaryEntry).filter(DiaryEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    dt = entry.created_at
    return {
        "id": entry.id,
        "date": dt.strftime("%Y-%m-%d") if dt else "",
        "timestamp": dt.strftime("%H:%M") if dt else "",
        "content": entry.content or entry.raw_transcript_fallback,
        "is_fallback": entry.is_fallback,
    }

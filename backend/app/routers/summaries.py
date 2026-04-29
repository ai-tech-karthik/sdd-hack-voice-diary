from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Summary, DiaryEntry

router = APIRouter(prefix="/summaries", tags=["summaries"])


@router.get("/{period}")
def get_summary(period: str, db: Session = Depends(get_db)):
    summary = db.query(Summary).filter(Summary.period_type == period).first()
    if summary:
        return {"content": summary.content, "partial": False}

    entry_count = db.query(DiaryEntry).count()
    return {
        "content": f"I only have {entry_count} day{'s' if entry_count != 1 else ''} of reflections so far — here's what I can share",
        "partial": True,
    }

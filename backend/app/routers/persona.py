from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.persona import get_graph_data

router = APIRouter(prefix="/persona", tags=["persona"])


@router.get("/graph")
def get_graph(db: Session = Depends(get_db)):
    return get_graph_data(db)

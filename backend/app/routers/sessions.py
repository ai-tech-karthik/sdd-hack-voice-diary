from fastapi import APIRouter

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.get("/context")
def get_session_context():
    return {"is_first_run": True}

@router.post("/start")
def start_session():
    return {"session_id": "placeholder", "signed_url": "placeholder"}

@router.post("/{session_id}/complete")
def complete_session(session_id: str):
    return {"status": "ok"}

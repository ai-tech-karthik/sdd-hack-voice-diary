from fastapi import APIRouter

router = APIRouter(prefix="/diary", tags=["diary"])

@router.get("/entries")
def get_entries():
    return []

@router.get("/entries/{entry_id}")
def get_entry(entry_id: str):
    return {"id": entry_id, "content": "placeholder"}
